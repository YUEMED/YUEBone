"""
TotalSegmentator API wrapper for Docker container.

This script provides a REST API wrapper around TotalSegmentator
for use in YUEBone Core.
"""

import os
import tempfile
import subprocess
from pathlib import Path
from typing import List, Dict, Any
import uvicorn
from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.responses import FileResponse
import json

app = FastAPI(title="TotalSegmentator API", version="1.0.0")


@app.get("/")
async def root():
    """Root endpoint."""
    return {"message": "TotalSegmentator API", "version": "1.0.0"}


@app.get("/health")
async def health():
    """Health check endpoint."""
    return {"status": "healthy"}


@app.get("/tasks")
async def get_tasks():
    """Get supported segmentation tasks."""
    tasks = {
        "total": {
            "name": "total",
            "description": "Total body segmentation (117 structures)",
            "structures": ["spleen", "kidney_right", "kidney_left", "liver", "stomach", "pancreas"]
        },
        "lung_vessels": {
            "name": "lung_vessels", 
            "description": "Lung vessels segmentation",
            "structures": ["lung_vessels"]
        },
        "cerebral_bleed": {
            "name": "cerebral_bleed",
            "description": "Cerebral hemorrhage segmentation", 
            "structures": ["cerebral_bleed"]
        },
        "hip_implant": {
            "name": "hip_implant",
            "description": "Hip implant segmentation",
            "structures": ["hip_implant"]
        },
        "pleural_pericard_effusion": {
            "name": "pleural_pericard_effusion",
            "description": "Pleural and pericardial effusion segmentation",
            "structures": ["pleural_effusion", "pericardial_effusion"]
        }
    }
    return tasks


@app.post("/segment")
async def segment_image(
    task: str,
    file: UploadFile = File(...)
):
    """
    Segment uploaded DICOM file.
    
    Args:
        task: Segmentation task name
        file: DICOM file upload
        
    Returns:
        Segmentation result file
    """
    try:
        # Create temporary directories
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            input_dir = temp_path / "input"
            output_dir = temp_path / "output"
            input_dir.mkdir()
            output_dir.mkdir()
            
            # Save uploaded file
            input_file = input_dir / file.filename
            with open(input_file, "wb") as f:
                content = await file.read()
                f.write(content)
            
            # Run TotalSegmentator
            cmd = [
                "TotalSegmentator",
                "-i", str(input_dir),
                "-o", str(output_dir),
                "-ta", task
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            if result.returncode != 0:
                raise HTTPException(
                    status_code=500,
                    detail=f"TotalSegmentator failed: {result.stderr}"
                )
            
            # Find output file
            output_file = output_dir / "seg.nii.gz"
            if not output_file.exists():
                raise HTTPException(
                    status_code=500,
                    detail="Segmentation output file not found"
                )
            
            # Return segmentation result
            return FileResponse(
                path=str(output_file),
                filename="segmentation.nii.gz",
                media_type="application/octet-stream"
            )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
