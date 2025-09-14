"""
Export module for segmentation results.

This module provides functionality for exporting segmentation results
to various formats (NIfTI, DICOM, STL, OBJ).
"""

import os
import tempfile
from pathlib import Path
from typing import Optional, Dict, Any
import numpy as np
try:
    import nibabel as nib
    NIBABEL_AVAILABLE = True
except ImportError:
    NIBABEL_AVAILABLE = False
from loguru import logger

from .segmentation import SegmentationResult


class ResultExporter:
    """Exports segmentation results to various formats."""
    
    def __init__(self):
        """Initialize result exporter."""
        self.supported_formats = ['nifti', 'dicom', 'stl', 'obj', 'png']
        logger.debug("Result exporter initialized")
    
    def export_to_file(self, result: SegmentationResult, format: str, output_path: str):
        """
        Export segmentation result to file.
        
        Args:
            result: SegmentationResult to export.
            format: Export format.
            output_path: Output file path.
            
        Raises:
            ValueError: If format is not supported.
        """
        if format not in self.supported_formats:
            raise ValueError(f"Unsupported format: {format}")
        
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        logger.info(f"Exporting segmentation result to {format} format: {output_path}")
        
        if format == 'nifti':
            self._export_nifti(result, output_path)
        elif format == 'dicom':
            self._export_dicom(result, output_path)
        elif format == 'stl':
            self._export_stl(result, output_path)
        elif format == 'obj':
            self._export_obj(result, output_path)
        elif format == 'png':
            self._export_png(result, output_path)
        
        logger.info(f"Export completed: {output_path}")
    
    def export_to_bytes(self, result: SegmentationResult, format: str) -> bytes:
        """
        Export segmentation result to bytes.
        
        Args:
            result: SegmentationResult to export.
            format: Export format.
            
        Returns:
            Exported data as bytes.
        """
        with tempfile.NamedTemporaryFile(suffix=f'.{format}') as temp_file:
            self.export_to_file(result, format, temp_file.name)
            with open(temp_file.name, 'rb') as f:
                return f.read()
    
    def _export_nifti(self, result: SegmentationResult, output_path: Path):
        """Export to NIfTI format."""
        if not NIBABEL_AVAILABLE:
            raise ImportError("nibabel is required for NIfTI export. Install with: pip install nibabel")
        
        # Create NIfTI image
        nii_img = nib.Nifti1Image(
            result.segmentation_array.astype(np.uint8),
            affine=result.input_series._get_affine_matrix()
        )
        
        # Save
        nib.save(nii_img, str(output_path))
        logger.debug(f"Exported NIfTI: {output_path}")
    
    def _export_dicom(self, result: SegmentationResult, output_path: Path):
        """Export to DICOM format."""
        # This is a simplified DICOM export
        # In practice, you'd need to create proper DICOM segmentation objects
        
        output_dir = output_path if output_path.is_dir() else output_path.parent
        if not output_path.is_dir():
            output_dir.mkdir(parents=True, exist_ok=True)
        
        # Export each slice as DICOM
        for i in range(result.segmentation_array.shape[0]):
            slice_data = result.segmentation_array[i]
            
            # Create DICOM dataset
            import pydicom
            ds = pydicom.Dataset()
            ds.SOPClassUID = "1.2.840.10008.5.1.4.1.1.66.4"  # Segmentation Storage
            ds.SOPInstanceUID = pydicom.uid.generate_uid()
            ds.SeriesInstanceUID = pydicom.uid.generate_uid()
            ds.StudyInstanceUID = result.input_series.study_uid
            
            # Add pixel data
            ds.PixelData = slice_data.tobytes()
            ds.Rows = slice_data.shape[0]
            ds.Columns = slice_data.shape[1]
            ds.BitsAllocated = 8
            ds.BitsStored = 8
            ds.HighBit = 7
            ds.PixelRepresentation = 0
            
            # Save
            slice_file = output_dir / f"seg_slice_{i:04d}.dcm"
            ds.save_as(str(slice_file))
        
        logger.debug(f"Exported DICOM series: {output_dir}")
    
    def _export_stl(self, result: SegmentationResult, output_path: Path):
        """Export to STL format."""
        try:
            import skimage.measure as measure
            from stl import mesh
            
            # Create mesh for each structure
            for structure_id, structure_name in result.structure_labels.items():
                if structure_id == 0:  # Skip background
                    continue
                
                # Get binary mask
                mask = result.get_structure_mask(structure_id)
                
                # Create mesh
                try:
                    vertices, faces, _, _ = measure.marching_cubes(
                        mask, level=0.5, spacing=result.input_series.spacing
                    )
                    
                    # Create STL mesh
                    stl_mesh = mesh.Mesh(np.zeros(faces.shape[0], dtype=mesh.Mesh.dtype))
                    for i, face in enumerate(faces):
                        for j in range(3):
                            stl_mesh.vectors[i][j] = vertices[face[j]]
                    
                    # Save
                    structure_file = output_path.with_suffix(f'_{structure_name}.stl')
                    stl_mesh.save(str(structure_file))
                    logger.debug(f"Exported STL for {structure_name}: {structure_file}")
                    
                except Exception as e:
                    logger.warning(f"Failed to create STL for {structure_name}: {e}")
        
        except ImportError:
            logger.error("Required packages for STL export not installed: scikit-image, numpy-stl")
            raise
    
    def _export_obj(self, result: SegmentationResult, output_path: Path):
        """Export to OBJ format."""
        try:
            import skimage.measure as measure
            
            # Create OBJ file
            with open(output_path, 'w') as f:
                f.write("# YUEBone Segmentation Export\n")
                f.write(f"# Task: {result.task}\n")
                f.write(f"# Structures: {result.num_structures}\n\n")
                
                vertex_offset = 0
                
                for structure_id, structure_name in result.structure_labels.items():
                    if structure_id == 0:  # Skip background
                        continue
                    
                    f.write(f"# Structure: {structure_name}\n")
                    
                    # Get binary mask
                    mask = result.get_structure_mask(structure_id)
                    
                    # Create mesh
                    try:
                        vertices, faces, _, _ = measure.marching_cubes(
                            mask, level=0.5, spacing=result.input_series.spacing
                        )
                        
                        # Write vertices
                        for vertex in vertices:
                            f.write(f"v {vertex[0]:.6f} {vertex[1]:.6f} {vertex[2]:.6f}\n")
                        
                        # Write faces (adjust indices for OBJ format)
                        for face in faces:
                            f.write(f"f {face[0] + vertex_offset + 1} {face[1] + vertex_offset + 1} {face[2] + vertex_offset + 1}\n")
                        
                        vertex_offset += len(vertices)
                        f.write("\n")
                        
                    except Exception as e:
                        logger.warning(f"Failed to create OBJ mesh for {structure_name}: {e}")
        
        except ImportError:
            logger.error("Required package for OBJ export not installed: scikit-image")
            raise
    
    def _export_png(self, result: SegmentationResult, output_path: Path):
        """Export to PNG format (2D slices)."""
        try:
            from PIL import Image
            
            # Create output directory
            output_dir = output_path if output_path.is_dir() else output_path.parent
            if not output_path.is_dir():
                output_dir.mkdir(parents=True, exist_ok=True)
            
            # Export each slice
            for i in range(result.segmentation_array.shape[0]):
                slice_data = result.segmentation_array[i]
                
                # Normalize to 0-255
                slice_normalized = ((slice_data / slice_data.max()) * 255).astype(np.uint8)
                
                # Create PIL image
                img = Image.fromarray(slice_normalized, mode='L')
                
                # Save
                slice_file = output_dir / f"seg_slice_{i:04d}.png"
                img.save(str(slice_file))
            
            logger.debug(f"Exported PNG slices: {output_dir}")
        
        except ImportError:
            logger.error("Required package for PNG export not installed: Pillow")
            raise
    
    def get_supported_formats(self) -> list:
        """Get list of supported export formats."""
        return self.supported_formats.copy()
