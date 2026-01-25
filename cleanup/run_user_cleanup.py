from Code.dataset_organization_validation.dataset_reorganization_validation import check_structure
from copy_raw_files_to_clean import copy_files, copy_additional_files
from get_accel_timestamps import traverse_and_extract
from motion_capture_file_alignment import match_motion_capture_files
from search_server_files import search_server
import pandas as pd
import shutil
import re

input_id = input("Input ID: ")
output_id = f"{int(input_id):04d}"

df = pd.read_csv("User_to_MoCap.csv")
# Filter the DataFrame to find the row with the given User ID
result = df.loc[df["User ID"] == int(input_id), "MoCapID"]
if not result.empty:
    print(f"MoCapID for User ID {input_id} is {result.iloc[0]}")
    mocap_username = result.iloc[0]
else:
    print(f"User ID {input_id} not found.")
    exit()


# Define the base path
# Update this path to point to your dataset location
base_path = f"/path/to/your/dataset/Data_from_motion_capture_lab/{input_id}"
output_path = f"./data/mocap_out/{output_id}"

# Create the Directory and Copy Phone Files
copy_files(base_path, output_path)

accel_timestamp_file = f"./data/mocap_out/tmp/{output_id}_accel_timestamps.csv"

# Get the Accelerometer timestamps
traverse_and_extract(output_path, accel_timestamp_file)

potential_additional_files = search_server(accel_timestamp_file, output_id)
if len(potential_additional_files.index) > 0:
    copy_additional_files(output_path, potential_additional_files)
else:
    print("No additional files found on the server.")

# Run it again to get the new ones
traverse_and_extract(output_path, accel_timestamp_file)

# Find the motion Capture Files
# If this returns none, then the user is not happy with the output and we should run this part again
matched_files_df = match_motion_capture_files(accel_timestamp_file, mocap_username)


# Copy in the Motion Capture Files
# For each entry in the dataframe of the matched file, copy the file to the appropriate directory, if the entry has no match, then delete the directory
for index, row in matched_files_df.iterrows():
    accel_directory = row["Accel Directory"]
    if row["Mocap File"].lower() == "no match":
        # Delete the directory that we found the accel in, theres no mocap for us to use
        shutil.rmtree(accel_directory)
        print(f"Deleted {accel_directory}, no matching mocap file found.")
    else:
        # Copy the file from the mocap directory to the accel directory
        # and rename it with the pattern defined
        # File name example: Cell Older 20 Day 105 sit type
        # Pattern: f"motion_capture_data__{username_to_lower_and_underscore}_{day_frome_filename}.csv
        mocap_directory = row["Mocap Directory"]
        mocap_directory = mocap_directory.replace("/home/$USER/", "/path/to/your/Library/Application Support/Mountain Duck/Volumes.noindex/public.rack3.bignet.work – SFTP.localized/")
        mocap_file = row["Mocap File"]
        # mocap_file = mocap_file.replace(".history.xml", "")

        username = mocap_username.lower().replace(" ", "-")
        day_number = [f"day-{x}" for x in re.findall(r"Day (\d+)", mocap_file)]
        if day_number == []:
            day_number = "day-xxx"
        source_path = f"{mocap_directory}/{mocap_file}.csv"
        dest_file = f"{accel_directory}/motion_capture_data__{username}_{day_number[0]}.csv"
        try:
            shutil.copy2(source_path, dest_file)
            print(f"Copied {source_path} to {dest_file}")
        except Exception as e:
            print("\nERROR: ")
            print(e)
            print("Source: ", source_path)
            print("Destination: ", dest_file)

# Validate the output
print("Validating the output...")
result = check_structure(output_path, single_user=True)
for user in result:
    print(f"\nUser ID: {user['User ID']}, Overall Status: {user['Overall Status']}")
    if user['Issues Found'] != 'No issues found.':
        print(f"Issues:\n{user['Issues Found']}")
    else:
        print("All checks passed.\n")
