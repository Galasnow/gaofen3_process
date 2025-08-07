import os

from osgeo import gdal

from config import polar_mode_tuple, generate_thumbnail
from utils.gaofen3_reader import GaoFen3
from utils.geocoding import geocoding
from utils.radiometric_calibrate import radiometric_calibrate
from utils.rpc_utils import parse_rpc_file
from utils.tools import initial_logging_formatter, create_folder, generate_thumbnail_jpg


def preprocess_gaofen3(dataset_root_path, output_dir):
    base_name = os.path.basename(dataset_root_path)
    if base_name.split('_')[-3] == 'L2':
        print(f'{base_name} is Level-2 product, skip')
        return
    if base_name.split('_')[-3] == 'L1B':
        print(f'{base_name} is Level-1B product, skip')
        return
    gaofen_3_product_info = GaoFen3(dataset_root_path)

    rpc_filename = [filename for filename in os.listdir(dataset_root_path) if filename.endswith('.rpc')].pop()
    rpc = parse_rpc_file(f'{dataset_root_path}/{rpc_filename}')
    tiff_filename_list = [filename for filename in os.listdir(dataset_root_path) if filename.endswith('.tiff')]

    qualify_value_dict = gaofen_3_product_info.qualify_value
    calibration_const_dict = gaofen_3_product_info.calibration_const_db

    for tiff_filename in tiff_filename_list:
        output_path = f'{output_dir}/{tiff_filename}'.replace('.tiff', '_warped.tif')
        if os.path.exists(output_path):
            print(f'corrected tif {os.path.basename(output_path)} exists, skip')
            continue
        polar_mode_type = tiff_filename.split('_')[-2]
        if polar_mode_type in polar_mode_tuple:
            qualify_value = qualify_value_dict[polar_mode_type]
            calibration_const = calibration_const_dict[polar_mode_type]
        else:
            qualify_value = list(qualify_value_dict.values()).pop()
            calibration_const = list(calibration_const_dict.values()).pop()
        tiff_path = f'{dataset_root_path}/{tiff_filename}'
        input_dataset = gdal.Open(tiff_path)

        radiometric_calibrated_output_path = f'{output_dir}/{tiff_filename}'.replace('.tiff', '_radiometric_calibrated_.tif')
        radiometric_calibrated_dataset = radiometric_calibrate(input_dataset, radiometric_calibrated_output_path, rpc, qualify_value, calibration_const,
                                                               write_temp_file=False)
        warped_dataset = geocoding(radiometric_calibrated_dataset, output_path)
        if generate_thumbnail:
            generate_thumbnail_jpg(warped_dataset)
        warped_dataset.Close()

if __name__ == "__main__":
    initial_logging_formatter()
    dataset_root_path = './datasets/GF3_SAY_UFS_017080_E109.1_N20.9_20191107_L1A_DH_L10004370372'
    out_dir = f'{dataset_root_path}/output/'
    create_folder(out_dir)
    preprocess_gaofen3(f'{dataset_root_path}', out_dir)
