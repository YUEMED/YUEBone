"""
Basic usage example for YUEBone Core.

This example demonstrates how to use YUEBone Core for DICOM segmentation.
"""

from pathlib import Path
from yuebone_core import YUEBoneCore


def main():
    """Basic usage example."""
    print("YUEBone Core - Basic Usage Example")
    print("=" * 40)
    
    # Initialize YUEBone Core
    print("Initializing YUEBone Core...")
    core = YUEBoneCore(device="auto")
    
    # List supported tasks
    print("\nSupported segmentation tasks:")
    tasks = core.get_supported_tasks()
    for task in tasks:
        print(f"  - {task}")
    
    # List supported formats
    print("\nSupported export formats:")
    formats = core.get_supported_formats()
    for format_name in formats:
        print(f"  - {format_name}")
    
    # Example usage (requires actual DICOM file)
    print("\nExample usage:")
    print("""
    # Load DICOM series
    series = core.load_dicom("path/to/dicom/series")
    
    # Perform segmentation
    result = core.segment(series, "total")
    
    # Export result
    core.export_result(result, "nifti", "output.nii.gz")
    """)
    
    print("\nFor command-line usage:")
    print("  yuebone segment input.dcm total -o output.nii.gz")
    print("  yuebone tasks")
    print("  yuebone info input.dcm")


if __name__ == "__main__":
    main()
