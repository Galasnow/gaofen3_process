import logging
import math
import os
import time
from typing import Callable

import cv2
import numpy as np
from osgeo import gdal, osr

osr.UseExceptions()


# TODO: read *.tar.gz

def time_it(func: Callable):
    """ decorator used to calculate time, use @time_it in front of any function definition """

    def wrapper(*args, **kwargs):
        time_start = time.time()
        ret = func(*args, **kwargs)
        time_end = time.time()
        logging.info(f'consumed time of "{getattr(func, "__name__")}" is : {str(time_end - time_start)} s')
        return ret

    return wrapper


def initial_logging_formatter():
    import logging
    logger = logging.getLogger()
    logger.setLevel(logging.INFO)
    formatter = logging.Formatter('%(asctime)s %(filename)s %(funcName)s [line:%(lineno)d] %(levelname)s %(message)s')

    # set print format
    sh = logging.StreamHandler()
    sh.setFormatter(formatter)
    logger.addHandler(sh)


def create_folder(path: str):
    existence = os.path.exists(path)
    if not existence:
        os.makedirs(path)


def generate_thumbnail_jpg(tiff_dataset: gdal.Dataset, resize_factor=0.125, min_size=4000):
    tiff_array = tiff_dataset.ReadAsArray()
    original_x_size = tiff_dataset.RasterXSize
    original_y_size = tiff_dataset.RasterYSize
    new_resize_factor = np.min(
        (np.max((float(min_size) / original_x_size, float(min_size) / original_y_size, resize_factor)), 1.0))
    new_shape = (round(original_y_size * new_resize_factor), round(original_x_size * new_resize_factor))
    new_jpg = cv2.resize(tiff_array, new_shape, interpolation=cv2.INTER_LINEAR)
    new_path = tiff_dataset.GetFileList().pop().replace('.tif', '_thumb.jpg')
    cv2.imwrite(new_path, new_jpg)


def warp_callback(complete, message, unknown):
    percent = round(complete * 100)
    if percent % 5 == 0:
        print(f'{percent}%', end='')
    else:
        print('.', end='')
    if percent == 100:
        print(f' finish')


def convert_resolution_meter_to_degree(resolution_in_meter, epsg_code=4326):
    # TODO: support other epsg
    if epsg_code != 4326:
        raise NotImplementedError(f'Unsupported epsg code: {epsg_code}. Only epsg:4326 is supported now.')
    spatial_ref = osr.SpatialReference()
    spatial_ref.ImportFromEPSG(epsg_code)
    resolution_in_degree = float(resolution_in_meter) / (2 * math.pi * spatial_ref.GetSemiMajor() / 360)
    return resolution_in_degree


if __name__ == "__main__":
    convert_resolution_meter_to_degree(10, 4326)
