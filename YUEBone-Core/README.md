# YUEBone-Core

Core DICOM processing pipeline with TotalSegmentator integration for CT/MRI segmentation.

## Features

- **DICOM Processing**: Load and validate DICOM series
- **TotalSegmentator Integration**: Docker-based segmentation using TotalSegmentator 2.5
- **Multiple Export Formats**: NIfTI, DICOM, STL, OBJ, PNG
- **Command-line Interface**: Easy-to-use CLI for segmentation
- **Python API**: Programmatic access for integration

## Installation

### Prerequisites

- Python 3.9+
- Docker (for TotalSegmentator)
- Required Python packages (see pyproject.toml)

### Install from source

```bash
git clone https://github.com/YUEMED/YUEBone.git
cd YUEBone/YUEBone-Core
pip install -e .
```

### Install dependencies

```bash
pip install -r requirements.txt
```

## Quick Start

### Command-line Usage

```bash
# Segment a DICOM series
yuebone segment input.dcm total -o output.nii.gz

# List supported tasks
yuebone tasks

# List supported formats
yuebone formats

# Get DICOM information
yuebone info input.dcm
```

### Python API Usage

```python
from yuebone_core import YUEBoneCore

# Initialize
core = YUEBoneCore(device="auto")

# Load DICOM
series = core.load_dicom("path/to/dicom/series")

# Segment
result = core.segment(series, "total")

# Export
core.export_result(result, "nifti", "output.nii.gz")
```

## Supported Tasks

- `total`: Total body segmentation (117 structures)
- `lung_vessels`: Lung vessels segmentation
- `cerebral_bleed`: Cerebral hemorrhage segmentation
- `hip_implant`: Hip implant segmentation
- `pleural_pericard_effusion`: Pleural and pericardial effusion segmentation

## Supported Formats

- **NIfTI**: Standard medical imaging format (.nii.gz)
- **DICOM**: DICOM segmentation objects
- **STL**: 3D mesh format for 3D printing
- **OBJ**: 3D mesh format for visualization
- **PNG**: 2D slice images

## Requirements

- Python 3.9+
- Docker
- pydicom
- SimpleITK
- numpy
- scipy
- Pillow
- requests
- docker
- pydantic
- loguru
- click
- tqdm

## Development

### Setup development environment

```bash
pip install -e ".[dev]"
pre-commit install
```

### Run tests

```bash
pytest
```

### Code formatting

```bash
black src/
isort src/
```

## License

MIT License - see LICENSE file for details.

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## Support

For issues and questions, please use the GitHub issue tracker.
