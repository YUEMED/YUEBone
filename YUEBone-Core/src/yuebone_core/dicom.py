"""
DICOM handling module.

This module provides functionality for loading, validating, and processing DICOM files.
"""

import os
from pathlib import Path
from typing import List, Optional, Tuple
import pydicom
import numpy as np
from loguru import logger


class DicomSeries:
    """
    Represents a DICOM series with metadata and pixel data.
    """
    
    def __init__(self, slices: List[pydicom.Dataset], series_uid: str):
        """
        Initialize DICOM series.
        
        Args:
            slices: List of DICOM datasets (slices).
            series_uid: Series UID.
        """
        self.slices = slices
        self.series_uid = series_uid
        self._pixel_array = None
        self._spacing = None
        self._origin = None
        
        # Sort slices by instance number
        self.slices.sort(key=lambda x: getattr(x, 'InstanceNumber', 0))
        
        logger.debug(f"Created DICOM series with {len(slices)} slices")
    
    @property
    def pixel_array(self) -> np.ndarray:
        """Get 3D pixel array."""
        if self._pixel_array is None:
            self._pixel_array = np.stack([slice.pixel_array for slice in self.slices])
        return self._pixel_array
    
    @property
    def spacing(self) -> Tuple[float, float, float]:
        """Get voxel spacing (z, y, x)."""
        if self._spacing is None:
            first_slice = self.slices[0]
            pixel_spacing = getattr(first_slice, 'PixelSpacing', [1.0, 1.0])
            slice_thickness = getattr(first_slice, 'SliceThickness', 1.0)
            self._spacing = (slice_thickness, pixel_spacing[0], pixel_spacing[1])
        return self._spacing
    
    @property
    def origin(self) -> Tuple[float, float, float]:
        """Get image origin (x, y, z)."""
        if self._origin is None:
            first_slice = self.slices[0]
            image_position = getattr(first_slice, 'ImagePositionPatient', [0.0, 0.0, 0.0])
            self._origin = tuple(image_position)
        return self._origin
    
    @property
    def shape(self) -> Tuple[int, int, int]:
        """Get image shape (z, y, x)."""
        return self.pixel_array.shape
    
    @property
    def modality(self) -> str:
        """Get imaging modality."""
        return getattr(self.slices[0], 'Modality', 'UNKNOWN')
    
    @property
    def study_uid(self) -> str:
        """Get study UID."""
        return getattr(self.slices[0], 'StudyInstanceUID', 'UNKNOWN')
    
    def _get_affine_matrix(self) -> np.ndarray:
        """Get affine transformation matrix for NIfTI export."""
        # Create identity matrix
        affine = np.eye(4)
        
        # Set spacing
        affine[0, 0] = self.spacing[2]  # x spacing
        affine[1, 1] = self.spacing[1]  # y spacing
        affine[2, 2] = self.spacing[0]  # z spacing
        
        # Set origin
        affine[0, 3] = self.origin[0]  # x origin
        affine[1, 3] = self.origin[1]  # y origin
        affine[2, 3] = self.origin[2]  # z origin
        
        return affine
    
    def get_metadata(self) -> dict:
        """Get series metadata."""
        first_slice = self.slices[0]
        return {
            'series_uid': self.series_uid,
            'study_uid': self.study_uid,
            'modality': self.modality,
            'shape': self.shape,
            'spacing': self.spacing,
            'origin': self.origin,
            'num_slices': len(self.slices),
            'patient_id': getattr(first_slice, 'PatientID', 'UNKNOWN'),
            'study_date': getattr(first_slice, 'StudyDate', 'UNKNOWN'),
            'study_time': getattr(first_slice, 'StudyTime', 'UNKNOWN'),
        }


class DicomLoader:
    """
    DICOM file loader and validator.
    """
    
    def __init__(self):
        """Initialize DICOM loader."""
        self.supported_modalities = ['CT', 'MR', 'PT', 'NM']
        logger.debug("DICOM loader initialized")
    
    def load(self, path: Path) -> DicomSeries:
        """
        Load DICOM series from file or directory.
        
        Args:
            path: Path to DICOM file or directory.
            
        Returns:
            DicomSeries object.
            
        Raises:
            ValueError: If no valid DICOM files found.
        """
        path = Path(path)
        
        if path.is_file():
            return self._load_single_file(path)
        elif path.is_dir():
            return self._load_directory(path)
        else:
            raise ValueError(f"Invalid path: {path}")
    
    def _load_single_file(self, file_path: Path) -> DicomSeries:
        """Load single DICOM file."""
        try:
            dataset = pydicom.dcmread(str(file_path))
            series_uid = getattr(dataset, 'SeriesInstanceUID', 'SINGLE_FILE')
            return DicomSeries([dataset], series_uid)
        except Exception as e:
            raise ValueError(f"Failed to load DICOM file {file_path}: {e}")
    
    def _load_directory(self, dir_path: Path) -> DicomSeries:
        """Load DICOM series from directory."""
        dicom_files = []
        
        # Find all DICOM files
        for file_path in dir_path.rglob('*'):
            if file_path.is_file() and self._is_dicom_file(file_path):
                try:
                    dataset = pydicom.dcmread(str(file_path))
                    dicom_files.append((file_path, dataset))
                except Exception as e:
                    logger.warning(f"Failed to read {file_path}: {e}")
        
        if not dicom_files:
            raise ValueError(f"No valid DICOM files found in {dir_path}")
        
        # Group by series UID
        series_groups = {}
        for file_path, dataset in dicom_files:
            series_uid = getattr(dataset, 'SeriesInstanceUID', 'UNKNOWN')
            if series_uid not in series_groups:
                series_groups[series_uid] = []
            series_groups[series_uid].append(dataset)
        
        # Use the largest series
        largest_series_uid = max(series_groups.keys(), key=lambda x: len(series_groups[x]))
        slices = series_groups[largest_series_uid]
        
        logger.info(f"Loaded {len(slices)} slices from series {largest_series_uid}")
        return DicomSeries(slices, largest_series_uid)
    
    def _is_dicom_file(self, file_path: Path) -> bool:
        """Check if file is a DICOM file."""
        # Check file extension
        dicom_extensions = {'.dcm', '.dicom', '.DCM', '.DICOM'}
        if file_path.suffix.lower() in dicom_extensions:
            return True
        
        # Check file header
        try:
            with open(file_path, 'rb') as f:
                header = f.read(132)
                return header[128:132] == b'DICM'
        except:
            return False
    
    def validate_series(self, series: DicomSeries) -> bool:
        """
        Validate DICOM series for segmentation.
        
        Args:
            series: DicomSeries to validate.
            
        Returns:
            True if valid, False otherwise.
        """
        try:
            # Check modality
            if series.modality not in self.supported_modalities:
                logger.warning(f"Unsupported modality: {series.modality}")
                return False
            
            # Check if we have pixel data
            if series.pixel_array is None:
                logger.warning("No pixel data found")
                return False
            
            # Check dimensions
            if len(series.shape) != 3:
                logger.warning(f"Expected 3D data, got shape: {series.shape}")
                return False
            
            # Check spacing
            if any(s <= 0 for s in series.spacing):
                logger.warning(f"Invalid spacing: {series.spacing}")
                return False
            
            logger.info("DICOM series validation passed")
            return True
            
        except Exception as e:
            logger.error(f"DICOM validation failed: {e}")
            return False
