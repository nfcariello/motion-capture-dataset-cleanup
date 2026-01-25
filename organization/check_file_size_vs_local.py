import os
import sys
import dotenv

dotenv.load_dotenv()

def build_file_map(base_path):
    """
    Walks through the directory at base_path and returns a dictionary
    mapping relative file paths to their sizes.
    """
    file_map = {}
    for root, dirs, files in os.walk(base_path):
        for f in files:
            full_path = os.path.join(root, f)
            rel_path = os.path.relpath(full_path, base_path)
            size = os.path.getsize(full_path)
            file_map[rel_path] = size
    return file_map

def main(server_dir, local_dir):
    # Check that the provided directories exist
    if not os.path.isdir(server_dir):
        print(f"Error: Server directory '{server_dir}' does not exist.")
        sys.exit(1)
    if not os.path.isdir(local_dir):
        print(f"Error: Local directory '{local_dir}' does not exist.")
        sys.exit(1)

    # Build file maps
    server_files = build_file_map(server_dir)
    local_files = build_file_map(local_dir)

    # Compare file sets
    server_set = set(server_files.keys())
    local_set = set(local_files.keys())

    missing_in_local = server_set - local_set
    extra_in_local = local_set - server_set

    # Check for files present in both but with different sizes
    size_mismatches = []
    intersection = server_set.intersection(local_set)
    for f in intersection:
        if server_files[f] != local_files[f]:
            size_mismatches.append((f, server_files[f], local_files[f]))

    # Report differences
    if missing_in_local or extra_in_local or size_mismatches:
        print("Differences found between the server and local directories:")

        if missing_in_local:
            print("\nFiles missing in local:")
            for f in sorted(missing_in_local):
                print(f"  {f}")

        if extra_in_local:
            print("\nExtra files in local (not in server):")
            for f in sorted(extra_in_local):
                print(f"  {f}")

        if size_mismatches:
            print("\nFiles with size mismatches:")
            for f, server_size, local_size in size_mismatches:
                print(f"  {f}: server_size={server_size}, local_size={local_size}")

        print("\nValidation FAILED.")
        sys.exit(1)
    else:
        print("All files match in name and size. Validation PASSED.")
        sys.exit(0)


if __name__ == "__main__":
    server_directory = os.getenv('SERVER_DATA_PATH')
    local_directory = os.getenv('DATA_PATH')

    main(server_directory, local_directory)
