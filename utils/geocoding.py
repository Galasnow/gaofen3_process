from osgeo import gdal

from config import output_x_resolution_in_meter, output_y_resolution_in_meter
from utils.rpc_utils import warp_by_rpc
from utils.tools import convert_resolution_meter_to_degree


def geocoding(input_dataset: gdal.Dataset, output_path):
    output_x_resolution_in_degree = convert_resolution_meter_to_degree(
        output_x_resolution_in_meter) if output_x_resolution_in_meter is not None else None
    output_y_resolution_in_degree = convert_resolution_meter_to_degree(
        output_y_resolution_in_meter) if output_y_resolution_in_meter is not None else None
    warped_dataset = warp_by_rpc(input_dataset, output_path,
                                 x_resolution=output_x_resolution_in_degree, y_resolution=output_y_resolution_in_degree)
    input_dataset.Close()
    return warped_dataset
