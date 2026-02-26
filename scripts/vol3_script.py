#!/usr/bin/env python3
"""
Volatility3 Batch Processor
Runs Volatility3 commands on multiple memory dump files and saves output to respective files.
"""

import subprocess
import os
import sys
from pathlib import Path

# Configuration
VOLATILITY_PATH = "/home/kali/volatility3/vol.py"  # Update this to your vol.py path if needed
INPUT_DIR = "./memory_dumps"  # Directory containing your memory dump files
OUTPUT_DIR = "./vol3_results"  # Directory to save results

# Memory dump files to process
MEMORY_FILES = [
    "WindowsXPProfessional.vmem",
    "zeus.vmem",
    "0zapftis.vmem",
    "coreflood.vmem",
    "memdump.mem"
]

# Volatility3 plugins to run on each file
PLUGINS = [
    "windows.info",
    "windows.pslist",
    "windows.psscan",
    "windows.cmdline",
    "windows.malfind",
    "windows.ldrmodules",
    "windows.handles",
    "windows.registry.hivelist",
    "windows.registry.hashdump",
    "windows.filescan"
]

def ensure_directories():
    """Create output directory if it doesn't exist."""
    os.makedirs(OUTPUT_DIR, exist_ok=True)

def run_volatility_command(memory_file, plugin, output_file):
    """Run a single Volatility3 command and save output to file."""
    input_path = os.path.join(INPUT_DIR, memory_file)
    
    # Check if input file exists
    if not os.path.exists(input_path):
        print(f"WARNING: Input file {input_path} not found, skipping...")
        return False
    
    if plugin == "windows.malfind" or plugin == "windows.cmdline" or plugin == "windows.handles":
        # Construct the volatility command
        cmd = [
	    "python3", VOLATILITY_PATH,
	    "-f", input_path,
	    plugin
	]
    else:
        # Construct the volatility command
        cmd = [
	    "python3", VOLATILITY_PATH,
	    "-r",
	    "pretty",
	    "-f", input_path,
	    plugin
	]
    
    print(f"Running: {' '.join(cmd)}")
    print(f"Output: {output_file}")
    
    try:
        # Run the command and capture output
        result = subprocess.run(
            cmd, 
            capture_output=True, 
            text=True, 
            timeout=300  # 5 minute timeout
        )
        
        # Write output to file
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(f"Command: {' '.join(cmd)}\n")
            f.write("=" * 80 + "\n\n")
            
            if result.returncode == 0:
                f.write("STDOUT:\n")
                f.write(result.stdout)
                if result.stderr:
                    f.write("\n\nSTDERR:\n")
                    f.write(result.stderr)
            else:
                f.write(f"Command failed with return code: {result.returncode}\n")
                f.write("STDERR:\n")
                f.write(result.stderr)
                f.write("\nSTDOUT:\n")
                f.write(result.stdout)
        
        if result.returncode == 0:
            print(f"Success: {plugin} on {memory_file}")
            return True
        else:
            print(f"Failed: {plugin} on {memory_file} (exit code: {result.returncode})")
            return False
            
    except subprocess.TimeoutExpired:
        print(f"Timeout: {plugin} on {memory_file}")
        with open(output_file, 'w') as f:
            f.write(f"Command timed out after 5 minutes: {' '.join(cmd)}\n")
        return False
        
    except Exception as e:
        print(f"Error: {plugin} on {memory_file} - {str(e)}")
        with open(output_file, 'w') as f:
            f.write(f"Error running command: {str(e)}\n")
        return False

def main():
    """Main function to process all files with all plugins."""
    print("Volatility3 Batch Processor")
    print("=" * 40)
    
    ensure_directories()
    
    total_commands = len(MEMORY_FILES) * len(PLUGINS)
    completed = 0
    successful = 0
    
    for memory_file in MEMORY_FILES:
        print(f"\nProcessing: {memory_file}")
        print("-" * 40)
        
        # Create subdirectory for this memory file
        file_output_dir = os.path.join(OUTPUT_DIR, Path(memory_file).stem)
        os.makedirs(file_output_dir, exist_ok=True)
        
        for plugin in PLUGINS:
            # Generate output filename
            output_filename = f"{Path(memory_file).stem}_{plugin.replace('.', '_')}.txt"
            output_path = os.path.join(file_output_dir, output_filename)
            
            # Run the command
            success = run_volatility_command(memory_file, plugin, output_path)
            
            completed += 1
            if success:
                successful += 1
                
            print(f"Progress: {completed}/{total_commands} commands completed\n")
    
    # Summary
    print("\n" + "=" * 50)
    print("SUMMARY")
    print("=" * 50)
    print(f"Total commands: {total_commands}")
    print(f"Successful: {successful}")
    print(f"Failed: {total_commands - successful}")
    print(f"Success rate: {(successful/total_commands)*100:.1f}%")
    print(f"\nResults saved in: {OUTPUT_DIR}")

if __name__ == "__main__":
    main()
