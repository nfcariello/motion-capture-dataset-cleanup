import os

def check_motion_capture_files(directory, size_threshold_mb=20):
    """
    Crawls through a directory and its subdirectories to check if files prefixed with
    'motion_capture' are larger than the specified size threshold (in MB). If not,
    it prints the file path.

    Parameters:
        directory (str): Path to the directory to crawl.
        size_threshold_mb (int): Size threshold in MB. Default is 24.
    """
    size_threshold_bytes = size_threshold_mb * 1024 * 1024  # Convert MB to bytes

    for root, _, files in os.walk(directory):
        for file in files:
            if file.startswith("motion_capture"):
                file_path = os.path.join(root, file)
                file_size = os.path.getsize(file_path)
                if file_size < size_threshold_bytes:
                    print(f"File below threshold: {file_path} ({file_size / (1024 * 1024):.2f} MB)")

if __name__ == "__main__":
    # Replace with your directory path
    directory_to_check = './data/mocap_test_data/'
    print(directory_to_check)
    check_motion_capture_files(directory_to_check)