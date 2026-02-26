#!/usr/bin/env python3
"""
Script to compare mutex names from a Windows mutex dump file with names in another text file.
"""

import re
import argparse
from pathlib import Path
from typing import Set, List, Tuple

def extract_mutex_names(mutex_file_path: str) -> Set[str]:
    """
    Extract mutex names from the mutex dump file.
    
    Args:
        mutex_file_path: Path to the mutex dump file
        
    Returns:
        Set of mutex names found in the file
    """
    mutex_names = set()
    
    try:
        with open(mutex_file_path, 'r', encoding='utf-8', errors='ignore') as file:
            for line in file:
                line = line.strip()
                
                # Skip header lines and empty lines
                if not line or line.startswith('Offset(P)') or line.startswith('---'):
                    continue
                
                # Split the line by whitespace and get the last part (name)
                parts = line.split()
                if len(parts) >= 6:  # Ensure we have enough columns
                    # The name is everything after the thread ID column
                    # Find where the thread ID ends and name begins
                    name_start_idx = -1
                    for i, part in enumerate(parts):
                        if ':' in part and part.replace(':', '').isdigit():
                            name_start_idx = i + 1
                            break
                    
                    if name_start_idx != -1 and name_start_idx < len(parts):
                        # Join remaining parts as the name might contain spaces
                        mutex_name = ' '.join(parts[name_start_idx:])
                        if mutex_name:  # Only add non-empty names
                            mutex_names.add(mutex_name)
                    else:
                        # If no thread ID found, assume last part is the name
                        mutex_name = parts[-1]
                        if mutex_name:
                            mutex_names.add(mutex_name)
                            
    except FileNotFoundError:
        print(f"Error: File '{mutex_file_path}' not found.")
        return set()
    except Exception as e:
        print(f"Error reading mutex file: {e}")
        return set()
    
    return mutex_names

def extract_names_from_text_file(text_file_path: str) -> Set[str]:
    """
    Extract all words/names from a text file.
    
    Args:
        text_file_path: Path to the comparison text file
        
    Returns:
        Set of words/names found in the file
    """
    names = set()
    
    try:
        with open(text_file_path, 'r', encoding='utf-8', errors='ignore') as file:
            content = file.read()
            
            # Extract words (you can modify this regex based on your needs)
            # This extracts alphanumeric words and some special characters
            words = re.findall(r'[a-zA-Z0-9_\-\.!:]+', content)
            names.update(words)
            
            # Also add full lines in case names span multiple words
            for line in content.splitlines():
                line = line.strip()
                if line:
                    names.add(line)
                    
    except FileNotFoundError:
        print(f"Error: File '{text_file_path}' not found.")
        return set()
    except Exception as e:
        print(f"Error reading comparison file: {e}")
        return set()
    
    return names

def find_matches(mutex_names: Set[str], comparison_names: Set[str]) -> Tuple[List[str], List[str]]:
    """
    Find exact and partial matches between mutex names and comparison names.
    
    Args:
        mutex_names: Set of mutex names
        comparison_names: Set of names to compare against
        
    Returns:
        Tuple of (exact_matches, partial_matches)
    """
    exact_matches = []
    partial_matches = []
    
    for mutex_name in mutex_names:
        # Check for exact matches (case-insensitive)
        for comp_name in comparison_names:
            if mutex_name.lower() == comp_name.lower():
                exact_matches.append((mutex_name, comp_name))
                break
        else:
            # Check for partial matches (case-insensitive)
            for comp_name in comparison_names:
                if (mutex_name.lower() in comp_name.lower() or 
                    comp_name.lower() in mutex_name.lower()):
                    partial_matches.append((mutex_name, comp_name))
    
    return exact_matches, partial_matches

def main():
    parser = argparse.ArgumentParser(description='Compare mutex names with names in another text file')
    parser.add_argument('mutex_file', help='Path to the mutex dump file')
    parser.add_argument('comparison_file', help='Path to the comparison text file')
    parser.add_argument('--output', '-o', help='Output file for results (optional)')
    parser.add_argument('--case-sensitive', action='store_true', help='Enable case-sensitive matching')
    
    args = parser.parse_args()
    
    print(f"Extracting mutex names from: {args.mutex_file}")
    mutex_names = extract_mutex_names(args.mutex_file)
    print(f"Found {len(mutex_names)} mutex names")
    
    print(f"\nExtracting names from: {args.comparison_file}")
    comparison_names = extract_names_from_text_file(args.comparison_file)
    print(f"Found {len(comparison_names)} comparison names")
    
    print("\nFinding matches...")
    exact_matches, partial_matches = find_matches(mutex_names, comparison_names)
    
    # Prepare results
    results = []
    results.append("MUTEX NAME COMPARISON RESULTS")
    results.append("=" * 50)
    results.append(f"Mutex file: {args.mutex_file}")
    results.append(f"Comparison file: {args.comparison_file}")
    results.append(f"Total mutex names: {len(mutex_names)}")
    results.append(f"Total comparison names: {len(comparison_names)}")
    results.append("")
    
    # Exact matches
    results.append(f"EXACT MATCHES ({len(exact_matches)}):")
    results.append("-" * 30)
    if exact_matches:
        for mutex_name, comp_name in exact_matches:
            results.append(f"  {mutex_name} == {comp_name}")
    else:
        results.append("  No exact matches found")
    results.append("")
    
    # Partial matches
    #results.append(f"PARTIAL MATCHES ({len(partial_matches)}):")
    #results.append("-" * 30)
    #if partial_matches:
    #    for mutex_name, comp_name in partial_matches:
    #        results.append(f"  {mutex_name} ~~ {comp_name}")
    #else:
    #    results.append("  No partial matches found")
    #results.append("")
    
    # All mutex names for reference
    #results.append("ALL MUTEX NAMES:")
    #results.append("-" * 20)
    #for name in sorted(mutex_names):
    #    results.append(f"  {name}")
    
    # Output results
    output_text = "\n".join(results)
    
    if args.output:
        try:
            with open(args.output, 'w', encoding='utf-8') as f:
                f.write(output_text)
            print(f"Results saved to: {args.output}")
        except Exception as e:
            print(f"Error saving to file: {e}")
    
    print(output_text)

if __name__ == "__main__":
    # If running without command line arguments, provide example usage
    import sys
    if len(sys.argv) == 1:
        print("Usage examples:")
        print("python mutexscan.py mutex_dump.txt suspicious_names.txt")
        print("python mutexscan.py mutex_dump.txt malware_names.txt -o results.txt")
        print("\nYou can also modify the script to hardcode file paths if needed.")
        
    else:
        main()
