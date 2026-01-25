import os

# Function to calculate the size of a file
def get_file_size(file_path):
    try:
        return os.path.getsize(file_path)
    except FileNotFoundError:
        return 0

# Function to convert bytes to megabytes
def bytes_to_mb(size_in_bytes):
    return size_in_bytes / (1024 * 1024)

# Function to list motion capture files and their sizes
def list_motion_capture_files(folder_path):
    motion_capture_files = []
    for root, dirs, files in os.walk(folder_path):
        for file in files:
            if "motion_capture" in file:
                file_path = os.path.join(root, file)
                file_size = get_file_size(file_path)
                file_size_mb = bytes_to_mb(file_size)
                motion_capture_files.append((file_path, file_size_mb))
    return motion_capture_files

# Define the root folder
root_folder = "./0083"  # Update with your root folder path

# Get the file list
motion_capture_files = list_motion_capture_files(root_folder)

# Print the results
for file_path, size in motion_capture_files:
    print(f"File: {file_path}, Size: {size:.2f} MB")