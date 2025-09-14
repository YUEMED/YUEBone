"""
Test script to verify YUEBone Core installation.

This script tests the basic functionality without requiring
actual DICOM files or Docker containers.
"""

import sys
from pathlib import Path

def test_imports():
    """Test that all modules can be imported."""
    print("Testing imports...")
    
    try:
        from yuebone_core import YUEBoneCore, DicomSeries, DicomLoader
        from yuebone_core.segmentation import SegmentationResult, SegmentationTask
        from yuebone_core.export import ResultExporter
        print("✅ All imports successful")
        return True
    except ImportError as e:
        print(f"❌ Import failed: {e}")
        return False

def test_core_initialization():
    """Test YUEBoneCore initialization."""
    print("Testing core initialization...")
    
    try:
        from yuebone_core import YUEBoneCore
        core = YUEBoneCore(device="cpu")
        
        # Test getting supported tasks
        tasks = core.get_supported_tasks()
        print(f"✅ Supported tasks: {tasks}")
        
        # Test getting supported formats
        formats = core.get_supported_formats()
        print(f"✅ Supported formats: {formats}")
        
        return True
    except Exception as e:
        print(f"❌ Core initialization failed: {e}")
        return False

def test_dicom_loader():
    """Test DICOM loader functionality."""
    print("Testing DICOM loader...")
    
    try:
        from yuebone_core.dicom import DicomLoader
        loader = DicomLoader()
        
        # Test supported modalities
        assert loader.supported_modalities == ['CT', 'MR', 'PT', 'NM']
        print("✅ DICOM loader initialized successfully")
        
        return True
    except Exception as e:
        print(f"❌ DICOM loader test failed: {e}")
        return False

def test_segmentation_task():
    """Test segmentation task creation."""
    print("Testing segmentation task...")
    
    try:
        from yuebone_core.segmentation import SegmentationTask
        
        task = SegmentationTask(
            name="test_task",
            description="Test segmentation task",
            structures=["structure1", "structure2"]
        )
        
        assert task.name == "test_task"
        assert task.description == "Test segmentation task"
        assert len(task.structures) == 2
        print("✅ Segmentation task created successfully")
        
        return True
    except Exception as e:
        print(f"❌ Segmentation task test failed: {e}")
        return False

def test_export_formats():
    """Test export format support."""
    print("Testing export formats...")
    
    try:
        from yuebone_core.export import ResultExporter
        
        exporter = ResultExporter()
        formats = exporter.get_supported_formats()
        
        expected_formats = ['nifti', 'dicom', 'stl', 'obj', 'png']
        for fmt in expected_formats:
            assert fmt in formats, f"Format {fmt} not supported"
        
        print(f"✅ Export formats supported: {formats}")
        return True
    except Exception as e:
        print(f"❌ Export format test failed: {e}")
        return False

def main():
    """Run all tests."""
    print("YUEBone Core - Installation Test")
    print("=" * 40)
    
    tests = [
        test_imports,
        test_core_initialization,
        test_dicom_loader,
        test_segmentation_task,
        test_export_formats,
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        if test():
            passed += 1
        print()
    
    print("Test Results:")
    print(f"  Passed: {passed}/{total}")
    print(f"  Failed: {total - passed}/{total}")
    
    if passed == total:
        print("🎉 All tests passed! YUEBone Core is ready to use.")
        return 0
    else:
        print("❌ Some tests failed. Please check the installation.")
        return 1

if __name__ == "__main__":
    sys.exit(main())
