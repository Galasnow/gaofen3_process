# gaofen-3 process
Process utils for Gaofen-3 (GF-3) SAR imagery
## Usage
### 1. Clone the repository.
    git clone https://github.com/Galasnow/crop_image.git

### 2. Install requirements. Conda env is recommended.
    cd crop_image
    conda create -n <name> python=3.12
    conda activate <name>
    pip install -r requirements.txt
    conda install conda-forge::gdal

### 3. Edit `config.py` according to your setting.

### 4. Run the script.
    python preprocess_gaofen3.py
    # batch extract .tar.gz of Gaofen-3
    python script/filter_and_extract_tar.py
    # batch preprocess
    python script/batch_preprocess_gaofen3.py

## Note
This is an experimental project, and it can't guarantee any functionality now.

## Reference
<https://github.com/senbox-org/microwave-toolbox/blob/7fa5bf288c47e7330c5402681e5ca05055394d28/sar-io/src/main/java/eu/esa/sar/io/gaofen3/Gaofen3Geocoding.java><br>
<https://github.com/plufengs/Gaofen-3/blob/master/_GF3_.py><br>
<https://blog.csdn.net/lidahuilidahui/article/details/116659207><br>