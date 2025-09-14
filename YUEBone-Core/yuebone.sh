#!/bin/bash
# YUEBone Core - Linux/Mac Shell Script
# This file provides easy access to YUEBone Core functionality

python3 simple_yuebone.py "$@"

if [ $? -ne 0 ]; then
    echo ""
    echo "Error: YUEBone Core failed with error code $?"
    echo ""
    echo "Make sure Python 3 is installed and available in PATH"
    echo "You can install Python 3 using your package manager:"
    echo "  Ubuntu/Debian: sudo apt install python3"
    echo "  CentOS/RHEL: sudo yum install python3"
    echo "  macOS: brew install python3"
    echo ""
    exit 1
fi
