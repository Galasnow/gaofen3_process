import datetime
import os
import sys
import tarfile

from tqdm import tqdm

from config import root_path


class GaoFenName:
    def __init__(self, filename):
        # filename: GF3_XXX_XXX(X)_XXXXXX_(E/W)XXX.X_(N/S)XXX.X_20XXXXXX_L1A_XX(XX)_L1XXXXXXXX
        self.filename = filename
        acquire_time_str = filename.split('_')[6]
        self.acquire_time = datetime.datetime.strptime(acquire_time_str, "%Y%m%d").date()

    def __lt__(self, other):
        return self.acquire_time < other.acquire_time

    def __gt__(self, other):
        return self.acquire_time == other.acquire_time

if __name__ == "__main__":
    tar_gz_s_path = root_path
    tar_gz_s_name_list = [filename for filename in os.listdir(tar_gz_s_path) if filename.startswith('GF3') and filename.endswith('.tar.gz') ]
    # logging.info(f'{tar_gz_s_name_list = }')
    acquire_time_list = [datetime.datetime.strptime(tar_gz_s_name.split('_')[6], "%Y%m%d").date() for tar_gz_s_name in tar_gz_s_name_list]
    # plt.plot(acquire_time_list, np.ones_like(acquire_time_list), marker='o')
    # plt.show()

    start_time = datetime.date(2017, 1, 1)
    end_time = datetime.date(2025, 8, 1)
    need_extract_filename_list = []
    for tar_gz_s_name in tar_gz_s_name_list:
        acquire_time_str = tar_gz_s_name.split('_')[6]
        acquire_time = datetime.datetime.strptime(acquire_time_str, "%Y%m%d").date()
        if start_time <= acquire_time <= end_time:
            need_extract_filename_list.append(GaoFenName(tar_gz_s_name))

    if len(need_extract_filename_list) == 0:
        print('warning! no needed file')
    need_extract_filename_list = sorted(need_extract_filename_list)
    sorted_need_extract_filename_list = [item.filename for item in need_extract_filename_list]
    print(f'{sorted_need_extract_filename_list = }')
    pbar = tqdm(need_extract_filename_list)
    pbar.set_description('need extract tar file')
    for item in pbar:
        print(f'{item.filename = }')
        tar_gz_s_name = item.filename
        file_path = f'{tar_gz_s_path}/{tar_gz_s_name}'
        output_path = file_path.replace('.tar.gz', '')
        if not os.path.exists(output_path):
            print('')
            with tarfile.open(file_path, mode='r:gz') as tar:
                total_files_length = len(tar.getmembers())
                for i, member in enumerate(tar.getmembers()):
                    if (3, 12) <= sys.version_info < (3, 14):
                        tar.extract(member, path=output_path, filter='data')
                    else:
                        tar.extract(member, path=output_path)
                    progress = (i + 1) / total_files_length * 100
                    print(f'Extracting {member.name}... {progress:.2f}%')
                print('')
        else:
            print(f'{tar_gz_s_name} seems to have be extracted, skip' )