"""
Command-line interface for YUEBone Core.

This module provides a CLI for running YUEBone segmentation from the command line.
"""

import sys
from pathlib import Path
from typing import Optional
import click
from loguru import logger

from .core import YUEBoneCore
from .dicom import DicomLoader


@click.group()
@click.option('--verbose', '-v', is_flag=True, help='Enable verbose logging')
@click.option('--device', default='auto', help='Device to use (auto, cpu, cuda)')
@click.pass_context
def main(ctx, verbose: bool, device: str):
    """YUEBone Core - DICOM segmentation with TotalSegmentator."""
    # Configure logging
    if verbose:
        logger.add(sys.stderr, level="DEBUG")
    else:
        logger.add(sys.stderr, level="INFO")
    
    # Store context
    ctx.ensure_object(dict)
    ctx.obj['device'] = device


@main.command()
@click.argument('input_path', type=click.Path(exists=True))
@click.argument('task', type=str)
@click.option('--output', '-o', type=click.Path(), help='Output file path')
@click.option('--format', '-f', default='nifti', help='Output format (nifti, dicom, stl, obj, png)')
@click.option('--model-path', help='Path to TotalSegmentator model weights')
@click.pass_context
def segment(ctx, input_path: str, task: str, output: Optional[str], format: str, model_path: Optional[str]):
    """Segment DICOM series using TotalSegmentator."""
    try:
        # Initialize YUEBone Core
        core = YUEBoneCore(model_path=model_path, device=ctx.obj['device'])
        
        # Load DICOM
        logger.info(f"Loading DICOM from: {input_path}")
        series = core.load_dicom(input_path)
        
        # Validate series
        loader = DicomLoader()
        if not loader.validate_series(series):
            logger.error("DICOM series validation failed")
            sys.exit(1)
        
        # Perform segmentation
        logger.info(f"Starting segmentation with task: {task}")
        result = core.segment(series, task)
        
        # Export result
        if output:
            logger.info(f"Exporting result to: {output}")
            core.export_result(result, format, output)
        else:
            # Default output path
            input_path_obj = Path(input_path)
            output_path = input_path_obj.parent / f"{input_path_obj.stem}_seg.{format}"
            logger.info(f"Exporting result to: {output_path}")
            core.export_result(result, format, str(output_path))
        
        logger.info("Segmentation completed successfully!")
        
    except Exception as e:
        logger.error(f"Segmentation failed: {e}")
        sys.exit(1)


@main.command()
@click.pass_context
def tasks(ctx):
    """List supported segmentation tasks."""
    try:
        core = YUEBoneCore(device=ctx.obj['device'])
        tasks = core.get_supported_tasks()
        
        click.echo("Supported segmentation tasks:")
        for task in tasks:
            task_info = core.segmentation_wrapper.get_task_info(task)
            if task_info:
                click.echo(f"  {task}: {task_info.description}")
            else:
                click.echo(f"  {task}")
        
    except Exception as e:
        logger.error(f"Failed to get tasks: {e}")
        sys.exit(1)


@main.command()
@click.pass_context
def formats(ctx):
    """List supported export formats."""
    try:
        core = YUEBoneCore(device=ctx.obj['device'])
        formats = core.get_supported_formats()
        
        click.echo("Supported export formats:")
        for format_name in formats:
            click.echo(f"  {format_name}")
        
    except Exception as e:
        logger.error(f"Failed to get formats: {e}")
        sys.exit(1)


@main.command()
@click.argument('input_path', type=click.Path(exists=True))
@click.pass_context
def info(ctx, input_path: str):
    """Display DICOM series information."""
    try:
        loader = DicomLoader()
        series = loader.load(Path(input_path))
        
        metadata = series.get_metadata()
        
        click.echo("DICOM Series Information:")
        click.echo(f"  Series UID: {metadata['series_uid']}")
        click.echo(f"  Study UID: {metadata['study_uid']}")
        click.echo(f"  Modality: {metadata['modality']}")
        click.echo(f"  Shape: {metadata['shape']}")
        click.echo(f"  Spacing: {metadata['spacing']}")
        click.echo(f"  Origin: {metadata['origin']}")
        click.echo(f"  Number of slices: {metadata['num_slices']}")
        click.echo(f"  Patient ID: {metadata['patient_id']}")
        click.echo(f"  Study Date: {metadata['study_date']}")
        click.echo(f"  Study Time: {metadata['study_time']}")
        
    except Exception as e:
        logger.error(f"Failed to get DICOM info: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()
