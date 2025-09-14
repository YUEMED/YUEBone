"""
YUEBone Core: Main processing pipeline class.

This module contains the main YUEBoneCore class that orchestrates
DICOM loading, segmentation, and result export.
"""

import os
import tempfile
from pathlib import Path
from typing import List, Optional, Union
from loguru import logger

from .dicom import DicomSeries, DicomLoader
from .segmentation import SegmentationResult, SegmentationTask, TotalSegmentatorWrapper
from .export import ResultExporter


class YUEBoneCore:
    """
    Main YUEBone processing pipeline.
    
    This class provides the core functionality for DICOM processing,
    segmentation using TotalSegmentator, and result export.
    """
    
    def __init__(self, model_path: Optional[str] = None, device: str = "auto"):
        """
        Initialize YUEBone Core.
        
        Args:
            model_path: Path to TotalSegmentator model weights. If None, uses default.
            device: Device to use for processing ('auto', 'cpu', 'cuda').
        """
        self.model_path = model_path
        self.device = device
        self.dicom_loader = DicomLoader()
        self.segmentation_wrapper = TotalSegmentatorWrapper(model_path, device)
        self.result_exporter = ResultExporter()
        
        logger.info(f"YUEBone Core initialized with device: {device}")
    
    def load_dicom(self, path: Union[str, Path]) -> DicomSeries:
        """
        Load DICOM series from file or directory.
        
        Args:
            path: Path to DICOM file or directory containing DICOM series.
            
        Returns:
            DicomSeries object containing the loaded DICOM data.
            
        Raises:
            FileNotFoundError: If the path doesn't exist.
            ValueError: If the path doesn't contain valid DICOM files.
        """
        path = Path(path)
        if not path.exists():
            raise FileNotFoundError(f"Path not found: {path}")
        
        logger.info(f"Loading DICOM from: {path}")
        dicom_series = self.dicom_loader.load(path)
        logger.info(f"Loaded DICOM series with {len(dicom_series.slices)} slices")
        
        return dicom_series
    
    def segment(self, series: DicomSeries, task: str) -> SegmentationResult:
        """
        Perform segmentation on DICOM series.
        
        Args:
            series: DicomSeries object to segment.
            task: Segmentation task name (e.g., 'total', 'lung_vessels').
            
        Returns:
            SegmentationResult object containing segmentation data.
            
        Raises:
            ValueError: If task is not supported.
            RuntimeError: If segmentation fails.
        """
        logger.info(f"Starting segmentation with task: {task}")
        
        # Validate task
        supported_tasks = self.get_supported_tasks()
        if task not in supported_tasks:
            raise ValueError(f"Unsupported task: {task}. Supported tasks: {supported_tasks}")
        
        # Perform segmentation
        try:
            result = self.segmentation_wrapper.segment(series, task)
            logger.info(f"Segmentation completed successfully for task: {task}")
            return result
        except Exception as e:
            logger.error(f"Segmentation failed: {e}")
            raise RuntimeError(f"Segmentation failed: {e}") from e
    
    def export_result(self, result: SegmentationResult, format: str, output_path: Optional[str] = None) -> bytes:
        """
        Export segmentation result to specified format.
        
        Args:
            result: SegmentationResult to export.
            format: Export format ('nifti', 'dicom', 'stl', 'obj').
            output_path: Optional output path. If None, returns bytes.
            
        Returns:
            Exported data as bytes if output_path is None, otherwise None.
            
        Raises:
            ValueError: If format is not supported.
        """
        logger.info(f"Exporting result to format: {format}")
        
        if output_path:
            self.result_exporter.export_to_file(result, format, output_path)
            logger.info(f"Result exported to: {output_path}")
            return b""
        else:
            data = self.result_exporter.export_to_bytes(result, format)
            logger.info(f"Result exported as bytes in format: {format}")
            return data
    
    def get_supported_tasks(self) -> List[str]:
        """
        Get list of supported segmentation tasks.
        
        Returns:
            List of supported task names.
        """
        return self.segmentation_wrapper.get_supported_tasks()
    
    def get_supported_formats(self) -> List[str]:
        """
        Get list of supported export formats.
        
        Returns:
            List of supported format names.
        """
        return self.result_exporter.get_supported_formats()
    
    def process_pipeline(self, 
                        input_path: Union[str, Path], 
                        task: str, 
                        output_format: str = "nifti",
                        output_path: Optional[str] = None) -> SegmentationResult:
        """
        Complete processing pipeline: load -> segment -> export.
        
        Args:
            input_path: Path to DICOM file or directory.
            task: Segmentation task name.
            output_format: Export format.
            output_path: Optional output path for export.
            
        Returns:
            SegmentationResult object.
        """
        logger.info(f"Starting complete pipeline: {input_path} -> {task} -> {output_format}")
        
        # Load DICOM
        series = self.load_dicom(input_path)
        
        # Segment
        result = self.segment(series, task)
        
        # Export
        self.export_result(result, output_format, output_path)
        
        logger.info("Complete pipeline finished successfully")
        return result
