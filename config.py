import numpy as np

polar_mode_tuple = ('HH', 'HV', 'VH', 'VV')

# Root path that include many "dataset_root_path". Only used for batch process
root_path = r'./datasets/'

# Dataset root path that include ".meta.xml", ".tif", ".rpc"
dataset_root_path = './datasets/GF3_SAY_UFS_025851_E120.5_N19.2_20210708_L1A_DH_L10005740003'

# Resolution of output file (m). Set "None" to keep original resolution
output_x_resolution_in_meter = None
output_y_resolution_in_meter = None

# Output data type of tif in numpy dtype format
output_dtype = np.uint8

# Output path of files. Set "None" to store output files at "dataset_root_path/output"
output_path_centralized = f'{root_path}/output'

# Whether to generate thumbnail for output tif or not
generate_thumbnail = True
