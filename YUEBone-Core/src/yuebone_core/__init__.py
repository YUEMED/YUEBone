"""
YUEBone-Core: Core DICOM processing pipeline with TotalSegmentator integration.

This module provides the core functionality for DICOM file processing,
segmentation using TotalSegmentator, and result export.
"""

from .core import YUEBoneCore
from .dicom import DicomSeries, DicomLoader
from .segmentation import SegmentationResult, SegmentationTask
from .export import ResultExporter

__version__ = "0.1.0"
__author__ = "YUE Medical"
__email__ = "dev@yuemedical.com"

__all__ = [
    "YUEBoneCore",
    "DicomSeries", 
    "DicomLoader",
    "SegmentationResult",
    "SegmentationTask",
    "ResultExporter",
]
