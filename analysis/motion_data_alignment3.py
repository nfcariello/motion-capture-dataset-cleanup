import os
import pandas as pd
from datetime import datetime, timedelta
from dotenv import load_dotenv
import pytz
import Code.functions as functions
import csv
import difflib

# Load environment variables from .env file
load_dotenv()

# Get the directory path from the environment variable
directory_path = os.getenv('DATA_PATH')

if not directory_path:
    raise ValueError(
        "DATA_PATH environment variable not set. Please ensure it is defined in the .env file.")

# Define session and trial folder expectations
EXPECTED_SESSIONS = [('session 1', 'session 1 new'),
                     ('session 2', 'session 2 new')]
EXPECTED_VALIDATION_FOLDERS = {
    'sit': ['sit and swipe', 'sit _ swipe'],
    'walk': ['walk and swipe', 'walk _ swipe']
    # 'sit': ['sit and write', 'sit and type'],
    # 'walk': ['walk and write', 'walk and type']
}

# Set to track used motion capture files
used_mocap_files = set()


# Function to convert epoch to EST-aware datetime
def convert_epoch_to_datetime(csv_file):
    try:
        # Define the EST timezone
        est = pytz.timezone('America/New_York')

        # Open the CSV file
        with open(csv_file, 'r') as file:
            reader = csv.reader(file, delimiter=',')
            for row in reader:
                try:
                    # Convert the first column to epoch time (in ms), then convert to UTC and localize to EST
                    epoch_time = float(row[0])
                    utc_time = datetime.utcfromtimestamp(
                        epoch_time / 1000)  # Convert ms to seconds
                    est_time = pytz.utc.localize(utc_time).astimezone(est)

                    # Return the EST datetime object (offset-aware) truncated to seconds
                    return est_time.replace(microsecond=0)
                except ValueError:
                    continue  # Invalid row, move to the next one
    except Exception as e:
        print(f"Error parsing timestamp from {csv_file}: {e}")
    return None


def extract_timestamp_without_seconds(folder_name):
    try:
        parts = folder_name.replace('_', '-').split('-')
        if len(parts) >= 5:
            # Try several datetime parsing strategies depending on the pattern
            date_combinations = [
                f"{parts[2]}-{parts[0]}-{parts[1]}",  # YYYY-MM-DD
                f"{parts[0]}-{parts[1]}-{parts[2]}",  # MM-DD-YYYY
                f"{parts[1]}-{parts[0]}-{parts[2]}"  # DD-MM-YYYY
            ]

            time_combinations = [
                f"{parts[3]}:{parts[4]}:00",  # HH:MM:SS
                f"{parts[4]}:{parts[3]}:00"  # MM:HH:SS
            ]

            # Attempt to parse each combination of date and time formats
            for date_str in date_combinations:
                for time_str in time_combinations:
                    try:
                        timestamp = datetime.strptime(f"{date_str} {time_str}",
                                                      "%Y-%m-%d %H:%M:%S").replace(
                            second=0)
                        return timestamp
                    except ValueError:
                        continue  # Try the next combination

        raise ValueError("Could not parse timestamp")

    except Exception as e:
        print(f"Error parsing timestamp from folder name {folder_name}: {e}")
    return None


def find_matching_mocap_file(phone_timestamp, mocap_df, session,
                             motion_trial_folder, mocap_user, session_dir):
    # Define the EST timezone
    est = pytz.timezone('America/New_York')

    # Sort the motion capture data in descending order based on timestamp
    mocap_df_sorted = mocap_df[
        (mocap_df['MoCap User'] == mocap_user)].copy()

    # Convert the 'Capture Date' column to datetime and localize to EST if naive
    mocap_df_sorted['Capture Date'] = pd.to_datetime(
        mocap_df_sorted['Capture Date'])
    mocap_df_sorted['Capture Date'] = mocap_df_sorted['Capture Date'].apply(
        lambda x: est.localize(x) if x.tzinfo is None else x)

    # Sort in descending order by the timestamp
    mocap_df_sorted.sort_values(by='Capture Date', ascending=False,
                                inplace=True)

    # Get the list of available files in the z_Motion directory
    z_motion_path = os.path.join(session_dir, 'z_Motion', motion_trial_folder)

    try:
        existing_files = os.listdir(z_motion_path)
    except FileNotFoundError:
        print(f"Directory {z_motion_path} not found.")
        return None, None, None

    # Try to map the files in z_Motion to timestamps using the CSV data
    file_timestamps = {}
    for file in existing_files:
        try:
            # Get the timestamp from the mocap_df for the given file, user, and session
            mocap_timestamp = get_mocap_file_timestamp(file.replace('.csv','').replace('Copy of ','').replace(' - Copy',''), mocap_df, mocap_user, session)
            if mocap_timestamp:
                file_timestamps[file] = mocap_timestamp
        except Exception as e:
            print(f"Could not process file {file}: {e}")

    # Now, let's search for a timestamp match in the available files
    for file, mocap_timestamp in file_timestamps.items():
        time_diff = abs((mocap_timestamp - phone_timestamp).total_seconds())
        if time_diff <= 120:  # Within the acceptable range of ±2 minutes
            if ("do not use" or "don't use") not in file.lower():
                if file not in used_mocap_files:
                    used_mocap_files.add(file)  # Mark as used
                    print(f"Matched {file} with timestamp {mocap_timestamp} (difference: {time_diff} seconds)")
                    return file, mocap_timestamp, time_diff

    # If no match found, print the available files and their timestamps
    print("\n")
    print(f"No exact match found for {phone_timestamp}.")
    if not file_timestamps:
        print(f'No matching entries found in CSV for user {mocap_user}, session {session}.')
        return None, None, None
    print("Available files and their timestamps:")
    for file, mocap_timestamp in file_timestamps.items():
        print(f"{file}: {mocap_timestamp}")

    # Suggest the file with the closest timestamp
    closest_file, closest_timestamp = min(file_timestamps.items(),
                                          key=lambda x: abs((x[1] - phone_timestamp).total_seconds()))
    closest_time_diff = abs((closest_timestamp - phone_timestamp).total_seconds())

    print(f"Suggested file based on closest timestamp: {closest_file}")
    print(f"Closest timestamp: {closest_timestamp}, difference: {closest_time_diff} seconds")

    # Prompt the user to select the suggested file or reject it
    print(f"Would you like to use the suggested file {closest_file}? (1=yes/0=no)")
    choice = int(input())

    if choice == 1:
        used_mocap_files.add(closest_file)  # Mark as used
        return closest_file, closest_timestamp, closest_time_diff
    else:
        print(f"Skipping {closest_file} and moving to next.")
        return None, None, None

def get_mocap_file_timestamp(file_name, mocap_df, mocap_user, session):
    try:
        # Look for a match in the mocap_df using file name, user, and session
        mocap_entry = mocap_df[
            (mocap_df['File'].str.contains(file_name, case=False, na=False)) &  # Soft match on file name
            (mocap_df['MoCap User'] == mocap_user) &
            (mocap_df['session'] == float(session.split(' ')[1]))
            ]

        if not mocap_entry.empty:
            capture_date_str = mocap_entry.iloc[0]['Capture Date']

            # Assuming the 'Capture Date' in your CSV is in string format, e.g., '2023-09-17 14:30:00'
            capture_date = datetime.strptime(capture_date_str, '%Y-%b-%d %H:%M:%S')

            # Define the EST timezone using pytz
            est = pytz.timezone('America/New_York')

            # Add the EST timezone to the datetime object
            capture_date_est = est.localize(capture_date)

            return capture_date_est
        else:
            print(f"No matching entry found in CSV for file {file_name}, user {mocap_user}, session {session}.")
            return None
    except Exception as e:
        print(f"Error processing mocap file {file_name} for user {mocap_user}, session {session}: {e}")
        return None


# Function to find a matching motion capture file based on the timestamp
# def find_matching_mocap_file(phone_timestamp, mocap_df, session,
#                              motion_trial_folder, mocap_user, session_dir):
#     # Define the EST timezone
#     est = pytz.timezone('America/New_York')
#
#     # Sort the motion capture data in descending order based on timestamp
#     mocap_df_sorted = mocap_df[
#         (mocap_df['session'] == float(session.split(' ')[1])) &
#         (mocap_df['MoCap User'] == mocap_user)].copy()
#
#     # Convert the 'Capture Date' column to datetime and localize to EST if naive
#     mocap_df_sorted['Capture Date'] = pd.to_datetime(
#         mocap_df_sorted['Capture Date'])
#     mocap_df_sorted['Capture Date'] = mocap_df_sorted['Capture Date'].apply(
#         lambda x: est.localize(x) if x.tzinfo is None else x)
#
#     # Sort in descending order by the timestamp
#     mocap_df_sorted.sort_values(by='Capture Date', ascending=False,
#                                 inplace=True)
#
#     z_motion_path = os.path.join(session_dir, 'z_Motion', motion_trial_folder)
#     existing_files = os.listdir(z_motion_path)
#
#     def check_file_existence(file_name, session_dir, trial_type, phone_timestamp):
#         z_motion_path = os.path.join(session_dir, 'z_Motion', trial_type)
#
#         # Try exact match first
#         file_path = os.path.join(z_motion_path, f"{file_name}.csv")
#         if os.path.exists(file_path):
#             return file_name
#
#         # Check for variations like ' - Copy'
#         file_path_copy = os.path.join(z_motion_path, f"{file_name} - Copy.csv")
#         if os.path.exists(file_path_copy):
#             return f"{file_name} - Copy"
#
#         # List all available files and prompt the user to select one
#         try:
#             print("\n")
#             existing_files = os.listdir(z_motion_path)
#             print(f'Attempting to Match {phone_timestamp} with {mocap_timestamp}, {file_name}')
#             print(
#                 f"File '{file_name}' not found in z_Motion directory {session_dir}/z_Motion/{trial_type}")
#             print("Available files:")
#             print(f"{0}. None of these")
#             for idx, f in enumerate(existing_files, 1):
#                 print(f"{idx}. {f}")
#
#             # Prompt user to select a file or indicate there's no correct file
#             choice = input(
#                 f"Select the correct file for {file_name} (enter number): ")
#             choice_idx = int(choice)
#
#             if choice_idx == 0:
#                 print(f"No correct file found for {file_name}. Skipping.")
#                 return None
#             elif 1 <= choice_idx <= len(existing_files):
#                 selected_file = existing_files[choice_idx - 1]
#                 print(f"Selected file: {selected_file}")
#                 return selected_file  # Return the selected file name without path
#             else:
#                 print("Invalid choice. Skipping.")
#                 return None
#         except FileNotFoundError as e:
#             print(f"Directory not found: {z_motion_path}")
#             return None
#
#     # TODO: This should first check to find the timestamp of the available files, if not found then it needs to alert
#     #  that the file was not found, then search for all available files, and say hey, these are potential other motion files
#     #  This will prevent multiple matches and potential overriding, and also ensure that the correct file is selected
#
#     # Try to find a match within +- 2 minutes (120 seconds)
#     for index, row in mocap_df_sorted.iterrows():
#         mocap_timestamp = row['Capture Date'].replace(
#             microsecond=0)  # Second-level precision
#         time_diff = abs((mocap_timestamp - phone_timestamp).total_seconds())
#
#         if time_diff <= 120 and row['File'] not in used_mocap_files:
#             if ("do not use" or "don't use") not in row['File'].lower():
#                 selected_file = check_file_existence(row['File'], session_dir,
#                                                      motion_trial_folder, phone_timestamp)
#                 if selected_file:
#                     used_mocap_files.add(selected_file)  # Mark as used
#                     return selected_file, mocap_timestamp, time_diff
#                 else:
#                     return None, None, None
#             else:
#                 print(f"Skipping file {row['File']} as it is marked as 'Do Not Use'")
#
#     return None, None, None


def get_session_duration(csv_file):
    try:
        # Define the EST timezone
        est = pytz.timezone('America/New_York')

        # Open the CSV file
        with open(csv_file, 'r') as file:
            reader = csv.reader(file, delimiter=',')
            timestamps = []

            for row in reader:
                try:
                    # Convert the first column (epoch time in ms) to a float and append it to the list
                    epoch_time = float(row[0])
                    utc_time = datetime.utcfromtimestamp(
                        epoch_time / 1000)  # Convert ms to seconds
                    est_time = pytz.utc.localize(utc_time).astimezone(est)
                    timestamps.append(est_time.replace(
                        microsecond=0))  # Store only second-level precision
                except ValueError:
                    continue  # Invalid row, move to the next one

            if timestamps:
                # Return the first and last timestamps
                return timestamps[0], timestamps[-1]
            else:
                return None, None  # No valid timestamps found

    except Exception as e:
        print(f"Error parsing timestamps from {csv_file}: {e}")
    return None, None

# Traverse and match with trials sorted by timestamp
def traverse_and_match_with_updates(directory_path, mocap_df, user_to_mocap):
    results = []
    limited_user_set = ['026', '034', '059', '067', '083']

    for user_folder in limited_user_set:
    # for user_folder in functions.listdir_nohidden(directory_path):
        user_id = user_folder.lower()  # Case-insensitive matching

        # Find corresponding MoCap user
        mocap_user_row = user_to_mocap[user_to_mocap['User ID'] == int(user_id)]
        if mocap_user_row.empty:
            print(f"MoCap user not found for user {user_id}")
            continue

        mocap_user = mocap_user_row.iloc[0]['MoCapID']

        # Traverse session folders with expected variations
        user_path = os.path.join(directory_path, user_folder)
        for session_variants in EXPECTED_SESSIONS:
            session_folder = next((sess for sess in session_variants if
                                   os.path.exists(
                                       os.path.join(user_path, sess.lower()))),
                                  None)
            if not session_folder:
                print(
                    f"Missing session folder: {session_variants} for user {user_id}")
                continue
            session_path = os.path.join(user_path, session_folder)

            # Traverse trial folders (Sit and Walk with variations)
            for trial_type, valid_folders in EXPECTED_VALIDATION_FOLDERS.items():
                trial_folder = next((folder for folder in valid_folders if
                                     os.path.exists(os.path.join(session_path,
                                                                 folder.lower()))),
                                    None)
                motion_trial_folder = next(
                    (folder for folder in valid_folders if
                     os.path.exists(os.path.join(session_path, 'z_Motion',
                                                 folder.lower()))),
                    None)
                if not trial_folder:
                    print(
                        f"Missing trial folder: {valid_folders} for user {user_id} in {session_folder}")
                    continue
                if not motion_trial_folder:
                    print(
                        f"Missing motion trial folder: {valid_folders} for user {user_id} in {session_folder}/z_Motion")
                    continue

                trial_path = os.path.join(session_path, trial_folder)
                motion_path = os.path.join(session_path, 'z_Motion',
                                           motion_trial_folder)

                # Create a list of trial instances with their timestamps
                trial_instances = []
                for trial_instance in os.listdir(trial_path):
                    trial_instance_path = os.path.join(trial_path,
                                                       trial_instance)
                    # Get the first and last timestamp to calculate session duration
                    folder_timestamp = extract_timestamp_without_seconds(trial_instance)
                    first_timestamp, last_timestamp = get_session_duration(
                        os.path.join(trial_instance_path, 'Accelerometer.csv'))

                    if first_timestamp and last_timestamp:
                        duration = (
                                last_timestamp - first_timestamp).total_seconds()  # Duration in seconds
                        trial_instances.append(
                            (trial_instance_path, first_timestamp, duration, trial_instance))
                        assert abs((folder_timestamp - last_timestamp.replace(
                            tzinfo=None)).total_seconds()) <= 60, f"Folder timestamp: {folder_timestamp}, First timestamp: {first_timestamp}"
                        # print(f"Folder timestamp: {folder_timestamp}, First timestamp: {first_timestamp}, Last timestamp: {last_timestamp}")

                # Sort the trial instances by first timestamp in ascending order
                sorted_trial_instances = sorted(trial_instances,
                                                key=lambda x: x[1],
                                                reverse=False)

                # Iterate through the sorted trials
                for trial_instance_path, trial_timestamp, duration, trial_instance_folder in sorted_trial_instances:
                    if not trial_timestamp:
                        print(
                            f"Skipping trial {trial_instance_path} for user {user_id}: Could not extract timestamp.")
                        continue

                    # Find matching motion capture file
                    mocap_file, mocap_timestamp, time_diff = find_matching_mocap_file(
                        trial_timestamp, mocap_df, session_folder.lower(),
                        motion_trial_folder.lower(), mocap_user, session_path)
                    if mocap_file:
                        results.append(
                            [user_id, mocap_user, session_folder, trial_folder, trial_instance_folder,
                             trial_timestamp, mocap_timestamp, mocap_file,
                             f"Matched with time difference of {time_diff} seconds",
                             duration])
                    else:
                        print(
                            f"No match found for {user_id} in {session_folder}/{trial_folder}/{trial_instance_folder}")
                        results.append(
                            [user_id, mocap_user, session_folder, trial_folder, trial_instance_folder,
                             trial_timestamp, None, None,
                             "No match within ±2 minutes", duration])

    # Return the matching results as a DataFrame
    columns = ['User ID', 'MoCap User', 'Session', 'Trial Type', 'Phone Folder',
               'Phone Timestamp', 'MoCap Timestamp', 'MoCap File', 'Notes',
               'Phone Session Duration (s)']
    return pd.DataFrame(results, columns=columns)


# Example usage:
# Load motion capture data and user-to-MoCap mappings from CSV
motion_capture_combined = pd.concat(
    [
     pd.read_csv('PD_MoCap_Data_with_User_and_Session.csv'),
     pd.read_csv('Older_MoCap_Data_with_User_and_Session.csv'),
     pd.read_csv('Young_MoCap_Data_with_User_and_Session.csv')
     ]
)
user_to_mocap = pd.read_csv('User_to_MoCap.csv')

# Run the matching process
matches_df = traverse_and_match_with_updates(directory_path,
                                             motion_capture_combined,
                                             user_to_mocap)

# Save results to a CSV
matches_df.to_csv('motion_capture_matches.csv', index=False)
