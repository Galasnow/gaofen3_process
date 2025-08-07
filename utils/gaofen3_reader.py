import os
from typing import Sequence
from xml.etree import ElementTree as ET
from xml.etree.ElementTree import Element

from config import polar_mode_tuple
from utils.gps_param_utils import GPSParam, ATTIParam


def decode_qualify_value(meta_root: Element):
    image_info = meta_root.find('imageinfo')
    qualify_value_dict = {}
    qualify_value_element = image_info.find('QualifyValue')
    if len(qualify_value_element):
        for qualify_value_name in polar_mode_tuple:
            qualify_value_str = qualify_value_element.find(qualify_value_name).text
            if qualify_value_str != 'NULL':
                qualify_value = float(qualify_value_str)
                qualify_value_dict[qualify_value_name] = qualify_value
    else:
        # some product don't have child node in 'QualifyValue',
        # such as GF3_MYN_SL_003459_E109.1_N21.0_20170406_L1A_HH_L10002290709
        polar_mode = meta_root.find('sensor').find('polarParams').find('polar').find('polarMode').text
        qualify_value_str = qualify_value_element.text
        if qualify_value_str != 'NULL':
            qualify_value = float(qualify_value_str)
            qualify_value_dict[polar_mode] = qualify_value
    return qualify_value_dict


def decode_calibration_const(meta_root: Element):
    process_info = meta_root.find('processinfo')
    calibration_const_dict = {}
    calibration_const_element = process_info.find('CalibrationConst')
    if len(calibration_const_element):
        for calibration_const_name in polar_mode_tuple:
            calibration_const_str = calibration_const_element.find(calibration_const_name).text
            if calibration_const_str != 'NULL':
                calibration_condt_db = float(calibration_const_str)
                calibration_const_dict[calibration_const_name] = calibration_condt_db
    else:
        # some product don't have child node in 'CalibrationConst',
        # such as GF3_MYN_SL_003459_E109.1_N21.0_20170406_L1A_HH_L10002290709
        polar_mode = meta_root.find('sensor').find('polarParams').find('polar').find('polarMode').text
        calibration_const_str = calibration_const_element.text
        if calibration_const_str != 'NULL':
            calibration_const_db = float(calibration_const_str)
            calibration_const_dict[polar_mode] = calibration_const_db
    return calibration_const_dict


class GaoFen3:
    def __init__(self, root_path):
        self.root_path = root_path
        self.meta_file_path = os.path.join(root_path, [filename for filename in os.listdir(root_path)
                                                       if filename.endswith('.meta.xml')].pop())
        assert os.path.basename(self.meta_file_path).replace('.meta.xml', '') == os.path.basename(root_path)
        meta_root = ET.parse(self.meta_file_path).getroot()

        qualify_value_dict = decode_qualify_value(meta_root)
        calibration_const_dict_db = decode_calibration_const(meta_root)
        if len(qualify_value_dict) == len(calibration_const_dict_db):
            self.qualify_value: dict[str, float] = qualify_value_dict
            self.calibration_const_db: dict[str, float] = calibration_const_dict_db
            self.polar_mode = tuple(qualify_value_dict.keys())
        else:
            if len(qualify_value_dict) > len(calibration_const_dict_db) == 1:
                self.polar_mode = tuple(qualify_value_dict.keys())
                self.qualify_value: dict[str, float] = qualify_value_dict
                self.calibration_const_db: dict[str, float] = {key: list(calibration_const_dict_db.values()).pop() for key in
                                                               self.polar_mode}
            elif 1 == len(qualify_value_dict) < len(calibration_const_dict_db):
                self.polar_mode = tuple(qualify_value_dict.keys())
                self.qualify_value: dict[str, float] = {key: list(qualify_value_dict.values()).pop() for key in
                                                        self.polar_mode}
                self.calibration_const_db: dict[str, float] = calibration_const_dict_db
            else:
                raise NotImplementedError(
                    f"Unrecognized Qualify value and Calibration const, they seems to don't match in {self.meta_file_path}")

        process_info = meta_root.find('processinfo')
        self.multilook_range_number = float(process_info.find('MultilookRange').text)
        self.multilook_azimuth_number = float(process_info.find('MultilookAzimuth').text)
        self.rpc_file_path = [filename for filename in os.listdir(root_path) if filename.endswith('.rpc')].pop()

        self.imaging_time_start = None
        self.imaging_time_end = None
        self.center_latitude = None
        self.center_longitude = None
        self.top_left_latitude = None
        self.top_left_longitude = None
        self.top_right_latitude = None
        self.top_right_longitude = None
        self.bottom_left_latitude = None
        self.bottom_left_longitude = None
        self.bottom_right_latitude = None
        self.bottom_right_longitude = None

        self.incidence_angle_near_range = None
        self.incidence_angle_far_ange = None

        self.gps_params: Sequence[GPSParam] | None = None
        self.atti_params: Sequence[ATTIParam] | None = None

        self.doppler_centroid_coefficient = None

    def __gt__(self, other):
        return self.imaging_time_start == other.imaging_time_start

    def __lt__(self, other):
        return self.imaging_time_start < other.imaging_time_start


if __name__ == "__main__":
    dataset_root_path = '../datasets/GF3_KAS_UFS_013225_E108.9_N20.8_20190213_L1A_DH_L10003829038'
    gaofen_3_product_info = GaoFen3(dataset_root_path)
