"""
Tests for YUEBone Core module.
"""

import pytest
import numpy as np
from pathlib import Path
from unittest.mock import Mock, patch

from yuebone_core.core import YUEBoneCore
from yuebone_core.dicom import DicomSeries, DicomLoader
from yuebone_core.segmentation import SegmentationResult


class TestYUEBoneCore:
    """Test cases for YUEBoneCore class."""
    
    def test_init(self):
        """Test YUEBoneCore initialization."""
        core = YUEBoneCore(device="cpu")
        assert core.device == "cpu"
        assert core.dicom_loader is not None
        assert core.segmentation_wrapper is not None
        assert core.result_exporter is not None
    
    def test_get_supported_tasks(self):
        """Test getting supported tasks."""
        core = YUEBoneCore()
        tasks = core.get_supported_tasks()
        assert isinstance(tasks, list)
        assert len(tasks) > 0
        assert "total" in tasks
    
    def test_get_supported_formats(self):
        """Test getting supported formats."""
        core = YUEBoneCore()
        formats = core.get_supported_formats()
        assert isinstance(formats, list)
        assert len(formats) > 0
        assert "nifti" in formats
    
    @patch('yuebone_core.core.DicomLoader')
    def test_load_dicom(self, mock_loader_class):
        """Test DICOM loading."""
        # Mock DICOM loader
        mock_loader = Mock()
        mock_series = Mock()
        mock_loader.load.return_value = mock_series
        mock_loader_class.return_value = mock_loader
        
        core = YUEBoneCore()
        result = core.load_dicom("test_path")
        
        assert result == mock_series
        mock_loader.load.assert_called_once_with(Path("test_path"))
    
    def test_load_dicom_file_not_found(self):
        """Test DICOM loading with non-existent file."""
        core = YUEBoneCore()
        
        with pytest.raises(FileNotFoundError):
            core.load_dicom("non_existent_path")
    
    @patch('yuebone_core.core.TotalSegmentatorWrapper')
    def test_segment(self, mock_wrapper_class):
        """Test segmentation."""
        # Mock segmentation wrapper
        mock_wrapper = Mock()
        mock_wrapper.get_supported_tasks.return_value = ["total"]
        mock_wrapper.segment.return_value = Mock()
        mock_wrapper_class.return_value = mock_wrapper
        
        core = YUEBoneCore()
        core.segmentation_wrapper = mock_wrapper
        
        mock_series = Mock()
        result = core.segment(mock_series, "total")
        
        assert result is not None
        mock_wrapper.segment.assert_called_once_with(mock_series, "total")
    
    def test_segment_unsupported_task(self):
        """Test segmentation with unsupported task."""
        core = YUEBoneCore()
        mock_series = Mock()
        
        with pytest.raises(ValueError):
            core.segment(mock_series, "unsupported_task")
    
    @patch('yuebone_core.core.ResultExporter')
    def test_export_result(self, mock_exporter_class):
        """Test result export."""
        # Mock result exporter
        mock_exporter = Mock()
        mock_exporter_class.return_value = mock_exporter
        
        core = YUEBoneCore()
        core.result_exporter = mock_exporter
        
        mock_result = Mock()
        core.export_result(mock_result, "nifti", "output.nii.gz")
        
        mock_exporter.export_to_file.assert_called_once_with(
            mock_result, "nifti", "output.nii.gz"
        )


class TestDicomSeries:
    """Test cases for DicomSeries class."""
    
    def test_init(self):
        """Test DicomSeries initialization."""
        mock_slices = [Mock() for _ in range(5)]
        series = DicomSeries(mock_slices, "test_uid")
        
        assert series.slices == mock_slices
        assert series.series_uid == "test_uid"
    
    def test_pixel_array_property(self):
        """Test pixel array property."""
        # Mock slices with pixel arrays
        mock_slices = []
        for i in range(3):
            mock_slice = Mock()
            mock_slice.pixel_array = np.random.rand(10, 10)
            mock_slices.append(mock_slice)
        
        series = DicomSeries(mock_slices, "test_uid")
        pixel_array = series.pixel_array
        
        assert pixel_array.shape == (3, 10, 10)
        assert isinstance(pixel_array, np.ndarray)
    
    def test_metadata(self):
        """Test metadata property."""
        mock_slice = Mock()
        mock_slice.Modality = "CT"
        mock_slice.StudyInstanceUID = "study_uid"
        mock_slice.PatientID = "patient_123"
        mock_slice.StudyDate = "20230101"
        mock_slice.StudyTime = "120000"
        mock_slice.PixelSpacing = [1.0, 1.0]
        mock_slice.SliceThickness = 2.0
        mock_slice.ImagePositionPatient = [0.0, 0.0, 0.0]
        mock_slice.pixel_array = np.random.rand(10, 10)
        
        series = DicomSeries([mock_slice], "series_uid")
        metadata = series.get_metadata()
        
        assert metadata['modality'] == "CT"
        assert metadata['study_uid'] == "study_uid"
        assert metadata['patient_id'] == "patient_123"
        assert metadata['num_slices'] == 1


if __name__ == "__main__":
    pytest.main([__file__])
