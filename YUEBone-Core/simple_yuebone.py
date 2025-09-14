#!/usr/bin/env python3
"""
Simple YUEBone Core - Standalone DICOM segmentation tool.

This is a simplified version that can run without complex dependencies.
It provides basic DICOM processing and TotalSegmentator integration.
"""

import os
import sys
import json
import subprocess
import tempfile
from pathlib import Path
from typing import List, Dict, Any, Optional


class SimpleYUEBone:
    """Simple YUEBone Core implementation."""
    
    def __init__(self):
        """Initialize Simple YUEBone."""
        self.supported_tasks = {
            'total': 'Total body segmentation (117 structures)',
            'lung_vessels': 'Lung vessels segmentation',
            'cerebral_bleed': 'Cerebral hemorrhage segmentation',
            'hip_implant': 'Hip implant segmentation',
            'pleural_pericard_effusion': 'Pleural and pericardial effusion segmentation'
        }
        
        self.supported_formats = ['nifti', 'dicom', 'png']
        print("Simple YUEBone Core initialized")
    
    def get_supported_tasks(self) -> List[str]:
        """Get supported segmentation tasks."""
        return list(self.supported_tasks.keys())
    
    def get_supported_formats(self) -> List[str]:
        """Get supported export formats."""
        return self.supported_formats.copy()
    
    def check_docker(self) -> bool:
        """Check if Docker is available."""
        try:
            result = subprocess.run(['docker', '--version'], 
                                  capture_output=True, text=True, timeout=10)
            return result.returncode == 0
        except (subprocess.TimeoutExpired, FileNotFoundError):
            return False
    
    def check_totalsegmentator_image(self) -> bool:
        """Check if TotalSegmentator Docker image is available."""
        try:
            result = subprocess.run(['docker', 'images', 'wasserth/totalsegmentator:latest'], 
                                  capture_output=True, text=True, timeout=10)
            return 'wasserth/totalsegmentator' in result.stdout
        except (subprocess.TimeoutExpired, FileNotFoundError):
            return False
    
    def pull_totalsegmentator_image(self) -> bool:
        """Pull TotalSegmentator Docker image."""
        print("Pulling TotalSegmentator Docker image...")
        try:
            result = subprocess.run(['docker', 'pull', 'wasserth/totalsegmentator:latest'], 
                                  capture_output=True, text=True, timeout=300)
            return result.returncode == 0
        except subprocess.TimeoutExpired:
            print("Timeout while pulling Docker image")
            return False
        except FileNotFoundError:
            print("Docker not found. Please install Docker first.")
            return False
    
    def segment_dicom(self, input_path: str, task: str, output_path: str) -> bool:
        """
        Segment DICOM using TotalSegmentator.
        
        Args:
            input_path: Path to DICOM file or directory
            task: Segmentation task name
            output_path: Output path for segmentation result
            
        Returns:
            True if successful, False otherwise
        """
        print(f"Starting segmentation: {input_path} -> {task} -> {output_path}")
        
        # Check if task is supported
        if task not in self.supported_tasks:
            print(f"Error: Unsupported task '{task}'. Supported tasks: {list(self.supported_tasks.keys())}")
            return False
        
        # Check Docker availability
        if not self.check_docker():
            print("Error: Docker is not available. Please install Docker first.")
            return False
        
        # Check if TotalSegmentator image exists
        if not self.check_totalsegmentator_image():
            print("TotalSegmentator Docker image not found. Pulling...")
            if not self.pull_totalsegmentator_image():
                print("Error: Failed to pull TotalSegmentator Docker image")
                return False
        
        try:
            # Create temporary directories
            with tempfile.TemporaryDirectory() as temp_dir:
                temp_path = Path(temp_dir)
                input_dir = temp_path / "input"
                output_dir = temp_path / "output"
                input_dir.mkdir()
                output_dir.mkdir()
                
                # Copy input to temp directory
                input_path_obj = Path(input_path)
                if input_path_obj.is_file():
                    # Single file
                    import shutil
                    shutil.copy2(input_path, input_dir / input_path_obj.name)
                else:
                    # Directory
                    import shutil
                    shutil.copytree(input_path, input_dir, dirs_exist_ok=True)
                
                # Run TotalSegmentator
                cmd = [
                    'docker', 'run', '--rm',
                    '-v', f'{input_dir}:/input',
                    '-v', f'{output_dir}:/output',
                    'wasserth/totalsegmentator:latest',
                    'TotalSegmentator',
                    '-i', '/input',
                    '-o', '/output',
                    '-ta', task
                ]
                
                print(f"Running command: {' '.join(cmd)}")
                result = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
                
                if result.returncode != 0:
                    print(f"Error: TotalSegmentator failed with return code {result.returncode}")
                    print(f"Error output: {result.stderr}")
                    return False
                
                # Copy result to output path
                seg_file = output_dir / "seg.nii.gz"
                if seg_file.exists():
                    import shutil
                    shutil.copy2(seg_file, output_path)
                    print(f"Segmentation completed successfully: {output_path}")
                    return True
                else:
                    print("Error: Segmentation output file not found")
                    return False
        
        except subprocess.TimeoutExpired:
            print("Error: Segmentation timed out")
            return False
        except Exception as e:
            print(f"Error: {e}")
            return False
    
    def get_dicom_info(self, input_path: str) -> Dict[str, Any]:
        """Get basic DICOM information."""
        try:
            # Try to use pydicom if available
            try:
                import pydicom
                ds = pydicom.dcmread(input_path)
                return {
                    'modality': getattr(ds, 'Modality', 'UNKNOWN'),
                    'patient_id': getattr(ds, 'PatientID', 'UNKNOWN'),
                    'study_date': getattr(ds, 'StudyDate', 'UNKNOWN'),
                    'series_uid': getattr(ds, 'SeriesInstanceUID', 'UNKNOWN'),
                    'study_uid': getattr(ds, 'StudyInstanceUID', 'UNKNOWN'),
                }
            except ImportError:
                return {
                    'modality': 'UNKNOWN',
                    'patient_id': 'UNKNOWN',
                    'study_date': 'UNKNOWN',
                    'series_uid': 'UNKNOWN',
                    'study_uid': 'UNKNOWN',
                    'note': 'pydicom not available for detailed info'
                }
        except Exception as e:
            return {'error': str(e)}


def main():
    """Main function for command-line usage."""
    import argparse
    
    parser = argparse.ArgumentParser(description='Simple YUEBone Core - DICOM segmentation')
    parser.add_argument('command', choices=['segment', 'tasks', 'formats', 'info', 'check'],
                       help='Command to run')
    parser.add_argument('--input', '-i', help='Input DICOM file or directory')
    parser.add_argument('--task', '-t', help='Segmentation task')
    parser.add_argument('--output', '-o', help='Output file path')
    parser.add_argument('--format', '-f', default='nifti', help='Output format')
    
    args = parser.parse_args()
    
    yuebone = SimpleYUEBone()
    
    if args.command == 'tasks':
        print("Supported segmentation tasks:")
        for task, description in yuebone.supported_tasks.items():
            print(f"  {task}: {description}")
    
    elif args.command == 'formats':
        print("Supported export formats:")
        for fmt in yuebone.supported_formats:
            print(f"  {fmt}")
    
    elif args.command == 'check':
        print("Checking system requirements...")
        print(f"Docker available: {yuebone.check_docker()}")
        print(f"TotalSegmentator image available: {yuebone.check_totalsegmentator_image()}")
    
    elif args.command == 'info':
        if not args.input:
            print("Error: --input required for info command")
            sys.exit(1)
        
        info = yuebone.get_dicom_info(args.input)
        print("DICOM Information:")
        for key, value in info.items():
            print(f"  {key}: {value}")
    
    elif args.command == 'segment':
        if not all([args.input, args.task, args.output]):
            print("Error: --input, --task, and --output required for segment command")
            sys.exit(1)
        
        success = yuebone.segment_dicom(args.input, args.task, args.output)
        if not success:
            sys.exit(1)
    
    else:
        print(f"Unknown command: {args.command}")
        sys.exit(1)


if __name__ == '__main__':
    main()
