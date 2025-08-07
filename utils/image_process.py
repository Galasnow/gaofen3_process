import numpy as np


def linear_stretch(image, output_dtype=np.uint8, stretch_percentile=0, out_image_min=0, out_image_max=255,
                   no_data_value=None):
    if no_data_value is not None:
        image[image == no_data_value] = np.nan
        stretch_min_value, stretch_max_value = np.nanpercentile(image, (stretch_percentile, 100 - stretch_percentile))
        image = np.nan_to_num(image, nan=0)
    else:
        stretch_min_value, stretch_max_value = np.percentile(image, (stretch_percentile, 100 - stretch_percentile))
    image = ((image - stretch_min_value) / (stretch_max_value - stretch_min_value) * (out_image_max - out_image_min))
    print(stretch_min_value, stretch_max_value)
    image = np.clip(image, out_image_min, out_image_max, out=image).astype(output_dtype)

    return image
