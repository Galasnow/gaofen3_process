from typing import Sequence

import numpy as np
from osgeo import gdal


def convert_np_dtype_to_gdal_type(dtype: np.dtype):
    match dtype:
        case 'uint8':
            gdal_type = gdal.GDT_Byte
        case 'int8':
            gdal_type = gdal.GDT_Int8
        case 'uint16':
            gdal_type = gdal.GDT_UInt16
        case 'int16':
            gdal_type = gdal.GDT_Int16
        case 'uint32':
            gdal_type = gdal.GDT_UInt32
        case 'int32':
            gdal_type = gdal.GDT_Int32
        case 'uint64':
            gdal_type = gdal.GDT_UInt64
        case 'int64':
            gdal_type = gdal.GDT_Int64
        case 'float32':
            gdal_type = gdal.GDT_Float32
        case 'float64':
            gdal_type = gdal.GDT_Float64
        case _:
            raise RuntimeError('Unknown numpy data type')
    return gdal_type


def export_tif(out_image: np.ndarray, output_path: str, geo_transform, projection,
               no_data_value: int | Sequence[int] | None = None):
    driver = gdal.GetDriverByName('GTiff')
    if out_image.ndim == 3:
        band_count = out_image.shape[-1]
    else:
        band_count = 1
    if no_data_value is not None:
        assert len(no_data_value) == band_count
    # Create a new GeoTIFF file to store the result
    out_gdal_type = convert_np_dtype_to_gdal_type(out_image.dtype)
    assert output_path.endswith('.tif')
    with driver.Create(output_path, out_image.shape[1], out_image.shape[0], band_count,
                       out_gdal_type, options=['COMPRESS=LZW']) as out_tiff:
        # Set the geotransform and projection information for the out TIFF based on the input tif
        out_tiff.SetGeoTransform(geo_transform)
        out_tiff.SetProjection(projection)

        # Write the out array to the first band of the new TIFF
        if out_image.ndim == 3:
            for i in range(out_image.shape[-1]):
                select_band = out_tiff.GetRasterBand(i + 1)
                select_band.SetNoDataValue(no_data_value[i])
                select_band.WriteArray(out_image[:, :, i])
        else:
            select_band = out_tiff.GetRasterBand(1)
            select_band.SetNoDataValue(no_data_value)
            select_band.WriteArray(out_image)

        # Write the data to disk
        out_tiff.FlushCache()
