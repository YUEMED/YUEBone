"""
Segmentation module with TotalSegmentator integration.

This module provides segmentation functionality using TotalSegmentator
via Docker container integration.
"""

import os
import tempfile
import json
from pathlib import Path
from typing import List, Optional, Dict, Any
import numpy as np
import docker
from loguru import logger

from .dicom import DicomSeries


class SegmentationTask:
    """Represents a segmentation task."""
    
    def __init__(self, name: str, description: str, structures: List[str]):
        self.name = name
        self.description = description
        self.structures = structures


class SegmentationResult:
    """Represents segmentation results."""
    
    def __init__(self, 
                 task: str, 
                 input_series: DicomSeries,
                 segmentation_array: np.ndarray,
                 structure_labels: Dict[int, str],
                 metadata: Dict[str, Any]):
        self.task = task
        self.input_series = input_series
        self.segmentation_array = segmentation_array
        self.structure_labels = structure_labels
        self.metadata = metadata
        
        logger.debug(f"Created segmentation result for task: {task}")
    
    @property
    def shape(self) -> tuple:
        """Get segmentation shape."""
        return self.segmentation_array.shape
    
    @property
    def num_structures(self) -> int:
        """Get number of segmented structures."""
        return len(self.structure_labels)
    
    def get_structure_mask(self, structure_id: int) -> np.ndarray:
        """Get binary mask for specific structure."""
        return (self.segmentation_array == structure_id).astype(np.uint8)
    
    def get_available_structures(self) -> List[str]:
        """Get list of available structure names."""
        return list(self.structure_labels.values())


class TotalSegmentatorWrapper:
    """Wrapper for TotalSegmentator Docker container."""
    
    def __init__(self, model_path: Optional[str] = None, device: str = "auto"):
        """
        Initialize TotalSegmentator wrapper.
        
        Args:
            model_path: Path to model weights (optional).
            device: Device to use ('auto', 'cpu', 'cuda').
        """
        self.model_path = model_path
        self.device = device
        self.docker_client = docker.from_env()
        self.container_name = "totalsegmentator"
        
        # Supported tasks
        self.supported_tasks = {
            'total': SegmentationTask(
                'total',
                'Total body segmentation (117 structures)',
                ['spleen', 'kidney_right', 'kidney_left', 'liver', 'stomach', 'pancreas']
            ),
            'lung_vessels': SegmentationTask(
                'lung_vessels',
                'Lung vessels segmentation',
                ['lung_vessels']
            ),
            'cerebral_bleed': SegmentationTask(
                'cerebral_bleed',
                'Cerebral hemorrhage segmentation',
                ['cerebral_bleed']
            ),
            'hip_implant': SegmentationTask(
                'hip_implant',
                'Hip implant segmentation',
                ['hip_implant']
            ),
            'pleural_pericard_effusion': SegmentationTask(
                'pleural_pericard_effusion',
                'Pleural and pericardial effusion segmentation',
                ['pleural_effusion', 'pericardial_effusion']
            ),
        }
        
        logger.info(f"TotalSegmentator wrapper initialized with device: {device}")
    
    def segment(self, series: DicomSeries, task: str) -> SegmentationResult:
        """
        Perform segmentation using TotalSegmentator.
        
        Args:
            series: DicomSeries to segment.
            task: Segmentation task name.
            
        Returns:
            SegmentationResult object.
            
        Raises:
            ValueError: If task is not supported.
            RuntimeError: If segmentation fails.
        """
        if task not in self.supported_tasks:
            raise ValueError(f"Unsupported task: {task}")
        
        logger.info(f"Starting TotalSegmentator segmentation for task: {task}")
        
        try:
            # Create temporary directories
            with tempfile.TemporaryDirectory() as temp_dir:
                temp_path = Path(temp_dir)
                input_dir = temp_path / "input"
                output_dir = temp_path / "output"
                input_dir.mkdir()
                output_dir.mkdir()
                
                # Save DICOM series
                self._save_dicom_series(series, input_dir)
                
                # Run TotalSegmentator
                segmentation_array = self._run_totalsegmentator(
                    input_dir, output_dir, task
                )
                
                # Create result
                result = SegmentationResult(
                    task=task,
                    input_series=series,
                    segmentation_array=segmentation_array,
                    structure_labels=self._get_structure_labels(task),
                    metadata={
                        'task': task,
                        'input_shape': series.shape,
                        'output_shape': segmentation_array.shape,
                        'num_structures': len(self._get_structure_labels(task))
                    }
                )
                
                logger.info(f"Segmentation completed successfully for task: {task}")
                return result
                
        except Exception as e:
            logger.error(f"Segmentation failed: {e}")
            raise RuntimeError(f"TotalSegmentator segmentation failed: {e}") from e
    
    def _save_dicom_series(self, series: DicomSeries, output_dir: Path):
        """Save DICOM series to directory."""
        for i, slice_data in enumerate(series.slices):
            output_file = output_dir / f"slice_{i:04d}.dcm"
            slice_data.save_as(str(output_file))
        
        logger.debug(f"Saved {len(series.slices)} DICOM slices to {output_dir}")
    
    def _run_totalsegmentator(self, input_dir: Path, output_dir: Path, task: str) -> np.ndarray:
        """Run TotalSegmentator Docker container."""
        try:
            # Check if container exists
            try:
                container = self.docker_client.containers.get(self.container_name)
                if container.status != 'running':
                    container.start()
            except docker.errors.NotFound:
                # Pull and run TotalSegmentator container
                logger.info("Pulling TotalSegmentator Docker image...")
                self.docker_client.images.pull("wasserth/totalsegmentator:latest")
                
                container = self.docker_client.containers.run(
                    "wasserth/totalsegmentator:latest",
                    name=self.container_name,
                    volumes={
                        str(input_dir): {'bind': '/input', 'mode': 'ro'},
                        str(output_dir): {'bind': '/output', 'mode': 'rw'}
                    },
                    detach=True,
                    remove=False
                )
            
            # Run segmentation command
            cmd = f"TotalSegmentator -i /input -o /output -ta {task}"
            logger.info(f"Running command: {cmd}")
            
            result = container.exec_run(cmd)
            if result.exit_code != 0:
                raise RuntimeError(f"TotalSegmentator failed: {result.output.decode()}")
            
            # Load segmentation result
            segmentation_file = output_dir / "seg.nii.gz"
            if not segmentation_file.exists():
                raise RuntimeError("Segmentation output file not found")
            
            # Load NIfTI file
            import nibabel as nib
            nii_img = nib.load(str(segmentation_file))
            segmentation_array = nii_img.get_fdata().astype(np.uint8)
            
            logger.info(f"Loaded segmentation with shape: {segmentation_array.shape}")
            return segmentation_array
            
        except Exception as e:
            logger.error(f"TotalSegmentator execution failed: {e}")
            raise
    
    def _get_structure_labels(self, task: str) -> Dict[int, str]:
        """Get structure labels for task."""
        # This is a simplified mapping - in reality, you'd load from TotalSegmentator
        task_info = self.supported_tasks[task]
        labels = {0: 'background'}
        
        for i, structure in enumerate(task_info.structures, 1):
            labels[i] = structure
        
        return labels
    
    def get_supported_tasks(self) -> List[str]:
        """Get list of supported tasks."""
        return list(self.supported_tasks.keys())
    
    def get_task_info(self, task: str) -> Optional[SegmentationTask]:
        """Get task information."""
        return self.supported_tasks.get(task)
