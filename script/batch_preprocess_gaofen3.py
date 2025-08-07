import logging
import os

from tqdm import tqdm

from config import output_path_centralized, root_path
from preprocess_gaofen3 import preprocess_gaofen3

from utils.tools import initial_logging_formatter, create_folder


if __name__ == "__main__":
    initial_logging_formatter()
    gaofen3_root_path_name_list = [folder for folder in os.listdir(root_path) if folder.startswith('GF3') and
                              os.path.isdir(os.path.join(root_path, folder))]
    logging.info(f'{gaofen3_root_path_name_list = }')
    for dataset_root_path_name in tqdm(gaofen3_root_path_name_list):
        logging.info(f'preprocessing {dataset_root_path_name}')
        if output_path_centralized is not None:
            out_dir = output_path_centralized
        else:
            out_dir = f'{root_path}/{dataset_root_path_name}/output/'
        create_folder(out_dir)
        preprocess_gaofen3(f'{root_path}/{dataset_root_path_name}', out_dir)
