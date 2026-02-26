#!/usr/bin/env python3
"""
Bulk Extractor Batch Processor

This script runs bulk_extractor on all files in the 'memory_dump' folder
and outputs results to organized subfolders in 'bulk_output'.
"""

import os
import subprocess
import sys
from pathlib import Path
import logging

def setup_logging():
    """Set up logging configuration"""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler('bulk_extractor_batch.log'),
            logging.StreamHandler(sys.stdout)
        ]
    )
    return logging.getLogger(__name__)

def check_bulk_extractor():
    """Check if bulk_extractor is available in PATH"""
    try:
        result = subprocess.run(['bulk_extractor', '-h'], 
                              capture_output=True, text=True, timeout=10)
        return True
    except (subprocess.TimeoutExpired, FileNotFoundError, subprocess.SubprocessError):
        return False

def create_directories():
    """Create necessary directories if they don't exist"""
    memory_dump_dir = Path('memory_dumps')
    bulk_output_dir = Path('bulk_output')
    
    if not memory_dump_dir.exists():
        memory_dump_dir.mkdir()
        print(f"Created directory: {memory_dump_dir}")
    
    if not bulk_output_dir.exists():
        bulk_output_dir.mkdir()
        print(f"Created directory: {bulk_output_dir}")
    
    return memory_dump_dir, bulk_output_dir

def get_files_to_process(memory_dump_dir):
    """Get list of files to process from memory_dump directory"""
    files = []
    for file_path in memory_dump_dir.iterdir():
        if file_path.is_file():
            files.append(file_path)
    return files

def run_bulk_extractor(input_file, output_dir, logger):
    """Run bulk_extractor on a single file"""
    try:
        # Basic bulk_extractor command
        cmd = [
            'bulk_extractor',
            '-e',
            'wordlist',
            '-o', str(output_dir),
            str(input_file)
        ]
        
        logger.info(f"Processing: {input_file.name}")
        logger.info(f"Command: {' '.join(cmd)}")
        
        # Run bulk_extractor
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=3600  # 1 hour timeout
        )
        
        if result.returncode == 0:
            logger.info(f"Successfully processed: {input_file.name}")
            return True
        else:
            logger.error(f"Error processing {input_file.name}:")
            logger.error(f"Return code: {result.returncode}")
            logger.error(f"STDERR: {result.stderr}")
            return False
            
    except subprocess.TimeoutExpired:
        logger.error(f"Timeout processing {input_file.name}")
        return False
    except Exception as e:
        logger.error(f"Exception processing {input_file.name}: {str(e)}")
        return False

def main():
    """Main function"""
    logger = setup_logging()
    logger.info("Starting bulk_extractor batch processing")
    
    # Check if bulk_extractor is available
    if not check_bulk_extractor():
        logger.error("bulk_extractor not found in PATH")
        logger.error("Please install bulk_extractor and ensure it's in your PATH")
        sys.exit(1)
    
    # Create directories
    memory_dump_dir, bulk_output_dir = create_directories()
    
    # Get files to process
    files_to_process = get_files_to_process(memory_dump_dir)
    
    if not files_to_process:
        logger.warning(f"No files found in {memory_dump_dir}")
        sys.exit(0)
    
    logger.info(f"Found {len(files_to_process)} files to process")
    
    # Process each file
    successful = 0
    failed = 0
    
    for file_path in files_to_process:
        # Create output subdirectory for this file
        file_output_dir = bulk_output_dir / file_path.stem
        file_output_dir.mkdir(exist_ok=True)
        
        # Run bulk_extractor
        if run_bulk_extractor(file_path, file_output_dir, logger):
            successful += 1
        else:
            failed += 1
    
    # Summary
    logger.info("="*50)
    logger.info("PROCESSING SUMMARY")
    logger.info(f"Total files: {len(files_to_process)}")
    logger.info(f"Successful: {successful}")
    logger.info(f"Failed: {failed}")
    logger.info("="*50)
    
    if failed > 0:
        sys.exit(1)

if __name__ == "__main__":
    main()
