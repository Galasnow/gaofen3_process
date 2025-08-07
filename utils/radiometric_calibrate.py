import logging

import numpy as np
from osgeo import gdal

from config import output_dtype
from utils.image_io import convert_np_dtype_to_gdal_type

gdal.UseExceptions()
gdal.SetConfigOption('GDAL_CACHEMAX', '8192')

def radiometric_calibrate(tiff_dataset: gdal.Dataset, output_path, rpc_dict, qualify_value, calibration_const_db, write_temp_file=False, temp_file_path=None):
    # reference: https://github.com/plufengs/Gaofen-3/blob/master/_GF3_.py
    tif_x_size = tiff_dataset.RasterXSize
    tif_y_size = tiff_dataset.RasterYSize
    logging.info('Reading image into memory ...')
    array = tiff_dataset.ReadAsArray().astype(np.float32)
    logging.info('Done')
    band_i = np.square(array[0, :, :])
    band_q = np.square(array[1, :, :])
    del array
    amplitude = np.sqrt(band_i + band_q)
    del band_i, band_q

    qualify_value_1a = qualify_value
    # qualify_value_1b = np.nanmax((amplitude * qualify_value_1a / 32767))
    # dn = amplitude / 32767.0 * qualify_value_1a / qualify_value_1b * 65535.0
    # del amplitude
    # k1 = dn * (qualify_value_1b / 65535.0)
    # del dn
    k1 = amplitude / 32767.0 * qualify_value_1a
    del amplitude
    linear_1b = k1 ** 2
    del k1
    # db_1b = 10.0 * np.log10(linear_1b + np.finfo(np.float32).tiny) - calibration_const_db
    # del linear_1b
    # calibrated_linear_1b = np.pow(10, db_1b)
    # del db_1b
    calibration_const_linear = np.pow(10, calibration_const_db / 10.0)
    calibrated_linear_1b = linear_1b / calibration_const_linear
    del linear_1b

    if np.issubdtype(output_dtype, np.integer):
        output_max_value = np.iinfo(output_dtype).max
    elif np.issubdtype(output_dtype, np.floating):
        output_max_value = 1.0
    else:
        raise RuntimeError(f'unsupported output dtype for {output_dtype}')
    output_array = np.clip(calibrated_linear_1b, 0.0, 1.0) * output_max_value
    del calibrated_linear_1b

    output_gdal_type = convert_np_dtype_to_gdal_type(output_array.dtype)

    if not write_temp_file:
        driver = gdal.GetDriverByName('MEM')
        output_dataset = driver.Create(output_path, tif_x_size, tif_y_size, 1,
                           output_gdal_type)
        for k in rpc_dict.keys():
            output_dataset.SetMetadataItem(k, rpc_dict[k], 'RPC')
        output_dataset.GetRasterBand(1).WriteArray(output_array)
    else:
        driver = gdal.GetDriverByName('GTiff')
        output_dataset = driver.Create(output_path, tif_x_size, tif_y_size, 1,
                           output_gdal_type, options=['COMPRESS=LZW', 'BIGTIFF=YES'])
        for k in rpc_dict.keys():
            output_dataset.SetMetadataItem(k, rpc_dict[k], 'RPC')
        output_dataset.GetRasterBand(1).WriteArray(output_array)
        output_dataset.FlushCache()
    del output_array
    return output_dataset