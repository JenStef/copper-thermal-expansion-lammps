import re
import csv
import sys

def parse_lammps_log(input_filepath, output_filepath):
    """
    Parses a LAMMPS log file to extract thermodynamic data blocks 
    and save them into a CSV file.
    """
    
    # Regex to match the start of a thermo data block (headers)
    # Refined to match 'Step' at the start of the line with flexible whitespace
    header_pattern = re.compile(r"^\s*Step\s+Temp\s+E_pair", re.IGNORECASE)
    
    # Regex to identify lines that contain only numerical data (optionally scientific notation)
    data_line_pattern = re.compile(r"^\s*([-+]?\d*\.?\d+(?:[eE][-+]?\d+)?(?:\s+|$))+")

    # Regex to identify the end of a thermo block
    end_pattern = re.compile(r"^\s*(Loop time|WARNING|ERROR)", re.IGNORECASE)

    extracted_data = []
    headers = None
    is_recording = False

    try:
        with open(input_filepath, 'r') as f:
            for line in f:
                clean_line = line.strip()
                if not clean_line:
                    continue

                # 1. Check for the header line to start recording
                if header_pattern.match(line):
                    headers = clean_line.split()
                    is_recording = True
                    continue
                
                # 2. If we are recording, check for data or end of block
                if is_recording:
                    if end_pattern.match(line):
                        is_recording = False
                        continue
                    
                    # Validate that this is a row of numbers
                    if data_line_pattern.match(line):
                        row_values = clean_line.split()
                        # Ensure row matches header length to avoid malformed lines
                        if headers and len(row_values) == len(headers):
                            extracted_data.append(row_values)
                    else:
                        # Non-numeric line encountered after starting data block
                        is_recording = False

        if not extracted_data:
            print("No tabular data found matching the expected pattern.")
            return

        # 3. Write to CSV
        with open(output_filepath, 'w', newline='') as csvfile:
            writer = csv.writer(csvfile)
            if headers:
                writer.writerow(headers)
            writer.writerows(extracted_data)
            
        print(f"Successfully parsed {len(extracted_data)} rows into {output_filepath}")

    except FileNotFoundError:
        print(f"Error: The file '{input_filepath}' was not found.")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")

if __name__ == "__main__":
    # Default filenames for testing
    input_file = "data_1300K.txt"
    output_file = "1300_thermo_data.csv"
    
    if len(sys.argv) > 1:
        input_file = sys.argv[1]
    if len(sys.argv) > 2:
        output_file = sys.argv[2]
        
    parse_lammps_log(input_file, output_file)
