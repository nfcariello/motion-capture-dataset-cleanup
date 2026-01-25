import os
import shutil
import re


# Define mappings for folder and file names
folder_mappings = {
    'Session 1': 'session_1',
    'Session 1 new': 'session_1',
    'Session 2': 'session_2',
    'Session 2 new': 'session_2',
    'Session 2 New': 'session_2',
    'Sit and Swipe': 'sit_and_swipe',
    'Sit and swipe': 'sit_and_swipe',
    'Sit _ swipe': 'sit_and_swipe',
    'Sit _ Swipe': 'sit_and_swipe',
    'Sit and type': 'sit_and_type',
    'Sit and Type': 'sit_and_type',
    'Sit _ type': 'sit_and_type',
    'Sit _ Type': 'sit_and_type',
    'Sit and Write': 'sit_and_type',
    'Sit and write': 'sit_and_type',
    'Sit _ write': 'sit_and_type',
    'Sit _ Write': 'sit_and_type',
    'Walk and Swipe': 'walk_and_swipe',
    'Walk and swipe': 'walk_and_swipe',
    'Walk _ swipe': 'walk_and_swipe',
    'Walk _ Swipe': 'walk_and_swipe',
    'Walk and type': 'walk_and_type',
    'Walk and Type': 'walk_and_type',
    'Walk _ type': 'walk_and_type',
    'Walk _ Type': 'walk_and_type',
    'Walk and Write': 'walk_and_type',
    'Walk and write': 'walk_and_type',
    'Walk _ write': 'walk_and_type',
    'Walk _ Write': 'walk_and_type',
    'Swiping': 'swiping',
    'Writing': 'typing',
    'Typing': 'typing',
    'Device data': '__device_data',
    'xtratrial': '',
    'xtratrials': '',
    'z_Motion': ''
}

file_mappings = {
    'Accelerometer.csv': 'accelerometer.csv',
    'Face-Tracking-Data.csv': 'face_tracking_data.csv',
    'Face Tracking Data.csv': 'face_tracking_data.csv',
    'Gyroscope.csv': 'gyroscope.csv',
    'Swipe-Data.csv': 'swipe_data.csv',
    'Keystrokes.csv': 'keystrokes_data.csv',
    'UserProperties.csv': 'user_properties.csv',
}


def copy_files(base_path, output_path):
    # Create the output folder if it doesn't exist
    os.makedirs(output_path, exist_ok=True)

    # Run the process
    process_directory(base_path, output_path)
    print(f"Processing and renaming completed. Folders and files are saved in '{output_path}'.")


def copy_additional_files(output_path, potential_files_df):
    os.makedirs(f'{output_path}/unknown', exist_ok=True)
    for _, row in potential_files_df.iterrows():
        directory = row["Path"]
        process_single_directory(directory, f'{output_path}/unknown', single_dir=True)



# Function to apply mappings to folder and file names
def apply_folder_mappings(name):
    return folder_mappings.get(name, name)

# Function to convert date-time format without the ID part in folder names
def convert_folder_name(name):
    if 'ID' in name:
    # Convert the date-time format in folder names, removing 'ID' part
        name = re.sub(
            r'^(\d+)-(\d+)-(\d+)[_-](\d+)-(\d+)([-_/]ID[-_/:]?\d+)?$',
            lambda m: f"{int(m.group(1)):02}-{int(m.group(2)):02}-{int(m.group(3)):04}_{int(m.group(4)):02}-{int(m.group(5)):02}",
            name
        )
        
    else:
        name = re.sub(
            r"(\d+)-(\d+)-(\d+)-(\d+)-(\d+)-\d+",
            lambda m: f"{int(m.group(2)):02}-{int(m.group(3)):02}-{int(m.group(1)):04}_{int(m.group(4)):02}-{int(m.group(5)):02}", 
            name
        )
    
    return name 

# Function to convert ID and timestamp in file names (if necessary)
def convert_id_and_timestamp(name):
    # This is where additional transformations can be applied if needed
    return name

# Function to process the directory structure
import os
import shutil

import os
import shutil

def process_single_directory(input_path, output_path, single_dir=False):
    """
    Process a directory structure or a single specified directory.

    Args:
        input_path (str): The root input directory or the specific directory if single_dir=True.
        output_path (str): The root output directory.
        single_dir (bool): If True, process only the specified input_path without recursion.
    """
    if single_dir:
        # Get the transformed name for the provided directory
        input_parent, input_dirname = os.path.split(input_path)
        transformed_dirname = apply_folder_mappings(input_dirname)
        transformed_dirname = convert_folder_name(transformed_dirname)

        # Create the correct transformed output directory
        new_folder_path = os.path.join(output_path, transformed_dirname)
        os.makedirs(new_folder_path, exist_ok=True)

        dirs_to_process = [input_path]  # Process only the provided directory
    else:
        dirs_to_process = [
            os.path.join(input_path, d) for d in os.listdir(input_path) if os.path.isdir(os.path.join(input_path, d))
        ]

    for root in dirs_to_process:
        relative_path = os.path.relpath(root, input_path) if not single_dir else transformed_dirname
        parts = relative_path.split(os.sep)

        # Rename folders based on mappings and convert date-time format in folder names
        for i, part in enumerate(parts):
            parts[i] = apply_folder_mappings(part)  # Apply standard folder mappings
            parts[i] = convert_folder_name(parts[i])  # Convert date-time format in folder names

        # Join the renamed parts to get the new folder path
        new_folder_path = os.path.join(output_path, *parts)
        os.makedirs(new_folder_path, exist_ok=True)

        # Process each file in the directory
        for file in os.listdir(root):
            src_file = os.path.join(root, file)
            if os.path.isfile(src_file):
                new_file_name = file_mappings.get(file, file)
                new_file_name = convert_id_and_timestamp(new_file_name)

                dest_file = os.path.join(new_folder_path, new_file_name)
                if 'z_Motion' in src_file:
                    continue
                else:
                    shutil.copy2(src_file, dest_file)

    print(f"Processing completed for {'entire directory structure' if not single_dir else f'single directory: {input_path}'}.")


def process_directory(input_path, output_path):
    for root, dirs, files in os.walk(input_path):
        # Replace folder names with mappings and apply date-time format conversion
        relative_path = os.path.relpath(root, input_path)
        parts = relative_path.split(os.sep)

        # Rename folders based on mappings and convert date-time format in folder names
        for i, part in enumerate(parts):
            parts[i] = apply_folder_mappings(part)  # Apply standard folder mappings
            parts[i] = convert_folder_name(parts[i])  # Convert date-time format in folder names

        # Join the renamed parts to get the new folder path
        new_folder_path = os.path.join(output_path, *parts)
        os.makedirs(new_folder_path, exist_ok=True)

        # Process each file
        for file in files:
            # Rename the file based on mappings
            new_file_name = file_mappings.get(file, file)
            # Convert ID and timestamp in the filename
            new_file_name = convert_id_and_timestamp(new_file_name)

            # Copy to the new path
            src_file = os.path.join(root, file)
            dest_file = os.path.join(new_folder_path, new_file_name)
            if 'z_Motion' in src_file:
                continue
            else:
                shutil.copy2(src_file, dest_file)