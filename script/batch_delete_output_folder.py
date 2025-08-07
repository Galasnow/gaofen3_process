import logging
import os
import shutil
import time

from utils.tools import initial_logging_formatter

if __name__ == "__main__":
    initial_logging_formatter()
    root_path = r'../datasets/'
    gaofen3_root_path_name_list = [folder for folder in os.listdir(root_path) if folder.startswith('GF3') and
                                   os.path.isdir(os.path.join(root_path, folder))]
    logging.info(f'{gaofen3_root_path_name_list = }')
    print(f'warning! program will delete "output" folder under these folder in 10 second. Please check before execute. ')
    time.sleep(10)
    for dataset_root_path_name in gaofen3_root_path_name_list:
        out_dir = f'{root_path}/{dataset_root_path_name}/output/'
        existence = os.path.exists(out_dir)
        if existence:
            shutil.rmtree(out_dir)