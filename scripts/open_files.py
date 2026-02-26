#!/usr/bin/env python3
"""
Script to extract File type handles from Volatility 3 handles output files.
Processes all *handles.txt files in subdirectories and creates corresponding
*file_handles.txt files with only File type entries.
"""

import os
import glob
import re
from pathlib import Path

def extract_file_handles(input_file, output_file):
    """
    Extract File type lines from handles output and write to new file.
    
    Args:
        input_file (str): Path to input handles.txt file
        output_file (str): Path to output file_handles.txt file
    """
    try:
        with open(input_file, 'r', encoding='utf-8') as f_in:
            lines = f_in.readlines()
        
        # Find header line and File type entries
        file_lines = []
        header_found = False
        
        for line in lines:
            # Look for the header line (contains PID, Process, Offset, etc.)
            if not header_found and ('PID' in line and 'Process' in line and 'Offset' in line):
                file_lines.append(line)
                header_found = True
                continue
            
            # Skip lines before header
            if not header_found:
                continue
                
            # Extract lines with "File" in the Type column
            # Volatility 3 handles output format: PID Process Offset HandleValue Type GrantedAccess Name
            if '\tFile\t' in line or ' File ' in line:
                file_lines.append(line)
        
        # Write extracted lines to output file
        if file_lines:
            with open(output_file, 'w', encoding='utf-8') as f_out:
                f_out.writelines(file_lines)
            print(f"Extracted {len(file_lines)-1} file handle entries from {input_file}")
            print(f"Output written to: {output_file}")
        else:
            print(f"No file handles found in {input_file}")
            
    except FileNotFoundError:
        print(f"Error: File not found - {input_file}")
    except Exception as e:
        print(f"Error processing {input_file}: {str(e)}")

def find_handles_files(base_directory="."):
    """
    Find all *handles.txt files in subdirectories.
    
    Args:
        base_directory (str): Base directory to search from
        
    Returns:
        list: List of paths to handles.txt files
    """
    pattern = os.path.join(base_directory, "**", "*handles.txt")
    return glob.glob(pattern, recursive=True)

def main():
    """Main function to process all handles files."""
    print("File Handles Extractor for Volatility 3 Output")
    print("=" * 50)
    
    # Get current directory or specify base directory
    base_dir = input("Enter base directory to search (press Enter for current directory): ").strip()
    if not base_dir:
        base_dir = "."
    
    # Check if base directory exists
    if not os.path.exists(base_dir):
        print(f"Error: Directory '{base_dir}' does not exist")
        return
    
    # Find all handles.txt files
    handles_files = find_handles_files(base_dir)
    
    if not handles_files:
        print(f"No *handles.txt files found in '{base_dir}' or its subdirectories")
        return
    
    print(f"Found {len(handles_files)} handles.txt file(s):")
    for f in handles_files:
        print(f"  - {f}")
    print()
    
    # Process each file
    processed = 0
    for handles_file in handles_files:
        # Generate output filename
        file_path = Path(handles_file)
        output_file = file_path.parent / f"{file_path.stem.replace('handles', 'file_handles')}.txt"
        
        print(f"Processing: {handles_file}")
        extract_file_handles(handles_file, str(output_file))
        processed += 1
        print()
    
    print(f"Processing complete! Processed {processed} file(s).")

if __name__ == "__main__":
    main()
