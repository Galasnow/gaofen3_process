import logging
import math
import os
from functools import partial

import numpy as np
import scipy
from osgeo import gdal

from config import output_dtype
from utils.image_io import convert_np_dtype_to_gdal_type
from utils.tools import time_it, initial_logging_formatter, warp_callback

rpc_version = 'RPC00B'
keys_in_rpc = ['errBias', 'errRand', 'lineOffset', 'sampOffset', 'latOffset', 'longOffset',
               'heightOffset', 'lineScale', 'sampScale', 'latScale', 'longScale', 'heightScale',
               'lineNumCoef', 'lineDenCoef', 'sampNumCoef', 'sampDenCoef'
               ]

keys_in_gdal = ['ERR_BIAS', 'ERR_RAND', 'LINE_OFF', 'SAMP_OFF', 'LAT_OFF', 'LONG_OFF',
                'HEIGHT_OFF', 'LINE_SCALE', 'SAMP_SCALE', 'LAT_SCALE',
                'LONG_SCALE', 'HEIGHT_SCALE', 'LINE_NUM_COEFF', 'LINE_DEN_COEFF',
                'SAMP_NUM_COEFF', 'SAMP_DEN_COEFF'
                ]


class RPC:
    def __init__(self):
        self.err_bias = None
        self.err_rand = None
        self.line_offset = None
        self.sample_offset = None
        self.latitude_offset = None
        self.latitude_scale = None
        self.longitude_offset = None
        self.longitude_scale = None
        self.line_scale = None
        self.sample_scale = None
        self.height_offset = None
        self.height_scale = None
        self.line_num_coefficient = None
        self.line_den_coefficient = None
        self.sample_num_coefficient = None
        self.sample_den_coefficient = None

    def __repr__(self):
        info = (f'RPC parameters:\n'
                f'err_bias = {self.err_bias}\n'
                f'err_rand = {self.err_rand}\n'
                f'line_offset = {self.line_offset}\n'
                f'sample_offset = {self.sample_offset}\n'
                f'latitude_offset = {self.latitude_offset}\n'
                f'longitude_offset = {self.longitude_offset}\n'
                f'height_offset = {self.height_offset}\n'
                f'line_scale = {self.line_scale}\n'
                f'sample_scale = {self.sample_scale}\n'
                f'latitude_scale = {self.latitude_scale}\n'
                f'longitude_scale = {self.longitude_scale}\n'
                f'height_scale = {self.height_scale}\n'
                f'line_num_coefficient = {self.line_num_coefficient}\n'
                f'line_den_coefficient = {self.line_den_coefficient}\n'
                f'sample_num_coefficient = {self.sample_num_coefficient}\n'
                f'sample_den_coefficient = {self.sample_den_coefficient}\n'
                )
        return info


@time_it
def read_rpc_parameters(rpc_file_path) -> RPC:
    keys_attr = [
        'err_bias',
        'err_rand',
        'line_offset',
        'sample_offset',
        'latitude_offset',
        'longitude_offset',
        'height_offset',
        'line_scale',
        'sample_scale',
        'latitude_scale',
        'longitude_scale',
        'height_scale',
        'line_num_coefficient',
        'line_den_coefficient',
        'sample_num_coefficient',
        'sample_den_coefficient',
    ]
    rpc = RPC()
    with open(rpc_file_path) as rpc_file:

        lines = rpc_file.readlines()
        lines = [line.replace('\n', '').replace('\t', '') for line in lines]

        key_attr = None
        value_list = []
        reading_vector = False
        for line in lines:
            if '=' in line:
                strings = line.split('=')
                key = strings[0].replace(' ', '')
                if key in keys_in_rpc:
                    index = keys_in_rpc.index(key)
                    if line.endswith(';'):
                        strings = line.split('=')
                        value = float(strings[-1].replace(';', '').replace(' ', ''))
                        # print(f'{value = }')
                        setattr(rpc, keys_attr[index], value)
                        continue
                    elif line.endswith('('):
                        key_attr = keys_attr[index]
                        # print(f'{key_attr = }')
                        reading_vector = True
                        continue
            else:
                if line.endswith(';'):
                    if reading_vector:
                        value = float(line.replace(';', '').replace(' ', '').replace(')', ''))
                        value_list.append(float(value))
                        setattr(rpc, key_attr, value_list)
                        reading_vector = False
                        key_attr = None
                        value_list = []
                elif line.endswith(','):
                    value = float(line.replace(',', '').replace(' ', ''))
                    value_list.append(float(value))

    return rpc


def parse_rpc_file(rpc_file_path) -> dict:
    # reference: https://blog.csdn.net/lidahuilidahui/article/details/116659207
    rpc_dict = {}
    with open(rpc_file_path) as rpc_file:
        text = rpc_file.read()
        for old, new in zip(keys_in_rpc, keys_in_gdal):
            text = text.replace(old, new)
        # 以‘;\n’作为分隔符
    text_list = text.split(';\n')
    # remove unused line
    text_list = text_list[3:-2]
    #
    text_list[0] = text_list[0].split('\n')[1]
    # 去掉制表符、换行符、空格
    text_list = [item.strip('\t').replace('\n', '').replace(' ', '') for item in text_list]

    for item in text_list:
        key, value = item.split('=')
        # remove '(' and ')'
        if '(' in value:
            value = value.replace('(', '').replace(')', '')
        rpc_dict[key] = value

    for key in keys_in_gdal[:12]:
        # 为正数添加符号‘+’
        if not rpc_dict[key].startswith('-'):
            rpc_dict[key] = '+' + rpc_dict[key]
        # 为归一化项和误差标志添加单位
        if key in ['LAT_OFF', 'LONG_OFF', 'LAT_SCALE', 'LONG_SCALE']:
            rpc_dict[key] = rpc_dict[key] + ' degrees'
        if key in ['LINE_OFF', 'SAMP_OFF', 'LINE_SCALE', 'SAMP_SCALE']:
            rpc_dict[key] = rpc_dict[key] + ' pixels'
        if key in ['ERR_BIAS', 'ERR_RAND', 'HEIGHT_OFF', 'HEIGHT_SCALE']:
            rpc_dict[key] = rpc_dict[key] + ' meters'

    # 处理有理函数项
    for key in keys_in_gdal[-4:]:
        values = []
        for item in rpc_dict[key].split(','):
            if not item.startswith('-'):
                values.append('+' + item)
            else:
                values.append(item)
            rpc_dict[key] = ' '.join(values)
    return rpc_dict


# reference: https://github.com/senbox-org/microwave-toolbox/blob/7fa5bf288c47e7330c5402681e5ca05055394d28/
# sar-io/src/main/java/eu/esa/sar/io/gaofen3/Gaofen3Geocoding.java
def evaluate_polygon(p, l, h, c, rpc_version):
    a = [1, l, p, h, l * p, l * h, p * h, math.pow(l, 2), math.pow(p, 2), math.pow(h, 2), p * l * h, math.pow(l, 3),
         l * math.pow(p, 2), l * math.pow(h, 2), p * math.pow(l, 2), math.pow(p, 3), p * math.pow(h, 2),
         h * math.pow(l, 2),
         h * math.pow(p, 2), math.pow(h, 3)]
    match rpc_version:
        case "RPC00A":
            idx = [0, 1, 2, 3, 4, 5, 6, 8, 9, 10, 7, 11, 14, 17, 12, 15, 18, 13, 16, 19]
        case "RPC00B":
            idx = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19]
        case _:
            raise RuntimeError("RPC-version not understood.")
    out = 0
    for i in range(len(c)):
        out += c[idx[i]] * a[i]
    return out


def geo_coordinates_2_image_position(rpc: RPC, rpc_version, latitude, longitude, height=0.0):
    p = (latitude - rpc.latitude_offset) / rpc.latitude_scale
    l = (longitude - rpc.longitude_offset) / rpc.latitude_scale
    h = (height - rpc.height_offset) / rpc.height_scale
    x = evaluate_polygon(p, l, h, rpc.sample_num_coefficient, rpc_version) / evaluate_polygon(p, l, h,
                                                                                              rpc.sample_den_coefficient)
    y = evaluate_polygon(p, l, h, rpc.line_num_coefficient, rpc_version) / evaluate_polygon(p, l, h,
                                                                                            rpc.line_den_coefficient)
    image_x = rpc.sample_offset + x * rpc.sample_scale
    image_y = rpc.line_offset + y * rpc.line_scale
    return image_x, image_y


def multi_variate_function(a: np.ndarray, rpc: RPC, rpc_version, image_x, image_y):
    x, y = geo_coordinates_2_image_position(rpc, rpc_version, a[0], a[1])
    return np.pow((image_x - x), 2) + np.pow((image_y - y), 2)


def image_position_2_geo_coordinates(rpc: RPC, image_x, image_y, initial_guess=None, rel_precision=1e-9):
    # absolute_precision = math.ulp(1)
    # TODO set center geo location as initial
    initial_position = np.asarray(initial_guess) if initial_guess is not None else np.asarray(
        [rpc.latitude_offset, rpc.longitude_offset])
    func = partial(multi_variate_function, rpc=rpc, rpc_version=rpc_version, image_x=image_x, image_y=image_y)
    optimize_result = scipy.optimize.minimize(fun=func, x0=initial_position, method='Powell',
                                              options={'maxiter': 1000, 'xtol': rel_precision})
    x, y = optimize_result['x']
    return x, y


def write_rpc_to_dataset(input_dataset: gdal.Dataset, rpc_dict, write_temp_file=False, temp_file_dir=''):
    tif_x_size = input_dataset.RasterXSize
    tif_y_size = input_dataset.RasterYSize
    image = input_dataset.ReadAsArray()
    if image.ndim == 3:
        band_count = image.shape[-1]
    else:
        band_count = 1

    out_gdal_type = convert_np_dtype_to_gdal_type(image.dtype)
    if not write_temp_file:
        driver = gdal.GetDriverByName('MEM')
        output_dataset = driver.Create(temp_file_dir, tif_x_size, tif_y_size, band_count,
                                       out_gdal_type)
        for k in rpc_dict.keys():
            output_dataset.SetMetadataItem(k, rpc_dict[k], 'RPC')
        if image.ndim == 3:
            for i in range(image.shape[-1]):
                output_dataset.GetRasterBand(i + 1).WriteArray(image[:, :, i])
        else:
            output_dataset.GetRasterBand(1).WriteArray(image)
    else:
        driver = gdal.GetDriverByName('GTiff')
        output_dataset = driver.Create(temp_file_dir, tif_x_size, tif_y_size, band_count,
                                       out_gdal_type, options=['COMPRESS=LZW', 'BIGTIFF=YES'])
        for k in rpc_dict.keys():
            output_dataset.SetMetadataItem(k, rpc_dict[k], 'RPC')
        if image.ndim == 3:
            for i in range(image.shape[-1]):
                output_dataset.GetRasterBand(i + 1).WriteArray(image[:, :, i])
        else:
            output_dataset.GetRasterBand(1).WriteArray(image)
        output_dataset.FlushCache()
    del image
    return output_dataset


# @time_it
def warp_by_rpc(input_dataset: gdal.Dataset, output_path, warp_memory_limit='8192', multi_thread=True,
                x_resolution=None, y_resolution=None):
    warp_options_specify = gdal.WarpOptions(xRes=x_resolution, yRes=y_resolution, dstSRS='epsg:4326',
                                            resampleAlg='cubic', rpc=True, multithread=multi_thread,
                                            warpMemoryLimit=warp_memory_limit,
                                            outputType=convert_np_dtype_to_gdal_type(np.dtype(output_dtype)),
                                            creationOptions=['COMPRESS=LZW', 'BIGTIFF=YES'],
                                            callback=warp_callback)
    print('Warping', end=' ')
    out_dataset = gdal.Warp(destNameOrDestDS=output_path, srcDSOrSrcDSTab=input_dataset, options=warp_options_specify)
    print(f'file after rpc correction: {os.path.basename(output_path)}')
    return out_dataset


if __name__ == "__main__":
    initial_logging_formatter()
    dataset_root_path = './datasets/GF3_SAY_UFS_025851_E120.5_N19.2_20210708_L1A_DH_L10005740003'

    rpc_filename = [filename for filename in os.listdir(dataset_root_path) if filename.endswith('.rpc')].pop()
    rpc = read_rpc_parameters(f'{dataset_root_path}/{rpc_filename}')
    print(f'{rpc = }')
    latitude = 20.863
    longitude = 109.078
    x, y = geo_coordinates_2_image_position(rpc, rpc_version, latitude, longitude)
    logging.info(f'{x = }')
    logging.info(f'{y = }')
    image_x = 14000
    image_y = 12000
    x, y = image_position_2_geo_coordinates(rpc, image_x, image_y)
    logging.info(f'{x = }')
    logging.info(f'{y = }')

    initial_guess = (19.1, 120.1)
    image_x = 14253
    image_y = 14778
    x, y = image_position_2_geo_coordinates(rpc, image_x, image_y, initial_guess)
    logging.info(f'{x = }')
    logging.info(f'{y = }')
