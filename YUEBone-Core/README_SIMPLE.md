# YUEBone-Core (Simple Version)

A simple, standalone DICOM segmentation tool using TotalSegmentator. This version requires minimal dependencies and can run with just Python and Docker.

## Quick Start

### Prerequisites

1. **Python 3.6+** - Download from [python.org](https://www.python.org/downloads/)
2. **Docker** - Download from [docker.com](https://www.docker.com/get-started)

### Installation

No installation required! Just download the files and run:

```bash
# Windows
python simple_yuebone.py --help

# Or use the batch file
yuebone.bat --help

# Linux/Mac
python3 simple_yuebone.py --help

# Or use the shell script
chmod +x yuebone.sh
./yuebone.sh --help
```

## Usage

### Check System Requirements

```bash
python simple_yuebone.py check
```

### List Supported Tasks

```bash
python simple_yuebone.py tasks
```

### List Supported Formats

```bash
python simple_yuebone.py formats
```

### Get DICOM Information

```bash
python simple_yuebone.py info --input path/to/dicom/file.dcm
```

### Segment DICOM

```bash
python simple_yuebone.py segment --input path/to/dicom --task total --output segmentation.nii.gz
```

## Supported Tasks

- `total`: Total body segmentation (117 structures)
- `lung_vessels`: Lung vessels segmentation
- `cerebral_bleed`: Cerebral hemorrhage segmentation
- `hip_implant`: Hip implant segmentation
- `pleural_pericard_effusion`: Pleural and pericardial effusion segmentation

## Supported Formats

- `nifti`: NIfTI format (.nii.gz) - Default
- `dicom`: DICOM format
- `png`: PNG images

## Examples

### Basic Segmentation

```bash
# Segment a DICOM file
python simple_yuebone.py segment -i scan.dcm -t total -o result.nii.gz

# Segment a DICOM directory
python simple_yuebone.py segment -i dicom_folder/ -t lung_vessels -o lung_seg.nii.gz
```

### Using Batch Files (Windows)

```cmd
# Check system
yuebone.bat check

# List tasks
yuebone.bat tasks

# Segment
yuebone.bat segment -i scan.dcm -t total -o result.nii.gz
```

### Using Shell Scripts (Linux/Mac)

```bash
# Make executable
chmod +x yuebone.sh

# Check system
./yuebone.sh check

# List tasks
./yuebone.sh tasks

# Segment
./yuebone.sh segment -i scan.dcm -t total -o result.nii.gz
```

## How It Works

1. **DICOM Input**: Accepts single DICOM files or directories
2. **Docker Integration**: Uses TotalSegmentator via Docker container
3. **Segmentation**: Runs TotalSegmentator with specified task
4. **Output**: Saves result in requested format

## Troubleshooting

### Common Issues

1. **"Docker not found"**
   - Install Docker Desktop
   - Make sure Docker is running
   - Add Docker to PATH

2. **"Python not found"**
   - Install Python 3.6+
   - Add Python to PATH
   - Use `python3` instead of `python`

3. **"TotalSegmentator image not found"**
   - The script will automatically pull the image
   - Make sure you have internet connection
   - Check Docker has enough disk space

4. **"Segmentation failed"**
   - Check DICOM file is valid
   - Ensure task is supported
   - Check Docker logs for errors

### Getting Help

1. Run `python simple_yuebone.py check` to verify setup
2. Check Docker is running: `docker ps`
3. Verify Python version: `python --version`
4. Check available space: `docker system df`

## File Structure

```
YUEBone-Core/
├── simple_yuebone.py      # Main Python script
├── yuebone.bat           # Windows batch file
├── yuebone.sh            # Linux/Mac shell script
├── README_SIMPLE.md      # This file
└── examples/             # Example files
```

## Advanced Usage

### Custom Docker Image

If you have a custom TotalSegmentator image:

```bash
# Edit simple_yuebone.py and change the image name
# From: wasserth/totalsegmentator:latest
# To: your-custom-image:tag
```

### Batch Processing

For multiple files, create a simple script:

```python
import os
import subprocess

input_dir = "dicom_files/"
output_dir = "results/"

for filename in os.listdir(input_dir):
    if filename.endswith('.dcm'):
        input_path = os.path.join(input_dir, filename)
        output_path = os.path.join(output_dir, f"{filename}_seg.nii.gz")
        
        cmd = [
            "python", "simple_yuebone.py", "segment",
            "--input", input_path,
            "--task", "total",
            "--output", output_path
        ]
        
        subprocess.run(cmd)
```

## License

MIT License - see LICENSE file for details.

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## Support

For issues and questions:
- Check the troubleshooting section above
- Create an issue on GitHub
- Contact: dev@yuemedical.com
