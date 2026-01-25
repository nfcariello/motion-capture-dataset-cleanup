import os
import csv
import dotenv

load_dotenv = dotenv.load_dotenv()

# Expected directory and file structure
EXPECTED_SESSIONS = ['session_1', 'session_2']
EXPECTED_VALIDATION_FOLDERS = {
    'Sit': ['sit_and_type', 'sit_and_swipe'],
    'Walk': ['walk_and_type' 'walk_and_swipe']
}
EXPECTED_FILES = ['accelerometer.csv', 'gyroscope.csv']
SWIPE_FILE = 'swipe_data.csv'
KEYSTROKES_FILE = 'keystrokes_data.csv'
EXPECTED_MOTION_FILE = 'motion_capture_data__'


def count_valid_folders(base_dir):
    summary = []

    # Iterate through each user directory
    for user_id in os.listdir(base_dir):
        user_path = os.path.join(base_dir, user_id)

        # Proceed only if it's a directory
        if os.path.isdir(user_path):
            user_summary = {
                'User ID': user_id,
                'Session 1 Sit Valid Folders': 0,
                'Session 1 Walk Valid Folders': 0,
                'Session 2 Sit Valid Folders': 0,
                'Session 2 Walk Valid Folders': 0,
                'Issues': []
            }

            # Check each expected session
            for session in EXPECTED_SESSIONS:
                actual_session_path = os.path.join(user_path, session)


                # If neither session path exists, skip to the next user
                if not os.path.exists(actual_session_path):
                    continue

                session_issues = []

                # Check each folder type in the session
                for activity, folders in EXPECTED_VALIDATION_FOLDERS.items():
                    valid_folder_count = 0

                    for folder in folders:
                        folder_path = os.path.join(actual_session_path, folder)

                        if os.path.exists(folder_path) and os.path.isdir(folder_path):
                            subfolders = [
                                f for f in os.listdir(folder_path)
                                if os.path.isdir(os.path.join(folder_path, f))
                            ]

                            # Check each subfolder for the required files
                            for subfolder in subfolders:
                                subfolder_path = os.path.join(folder_path, subfolder)
                                files_in_subfolder = os.listdir(subfolder_path)
                                missing_files = []

                                satisfied_trial = False
                                if SWIPE_FILE not in files_in_subfolder and KEYSTROKES_FILE not in files_in_subfolder:
                                    missing_files.append("Swipe and/or Keystrokes file")
                                    session_issues.append(
                                        f'Missing "{SWIPE_FILE}" or "{KEYSTROKES_FILE}" in "{subfolder}" in {session}. '
                                        f'Found files: {files_in_subfolder}'
                                    )
                                else:
                                    satisfied_trial = True
                                if not any([file.startswith(EXPECTED_MOTION_FILE) for file in files_in_subfolder]):
                                    session_issues.append(f"Missing motion capture file in {subfolder_path} for {folder} in {session}.")
                                    missing_files.append(EXPECTED_MOTION_FILE)
                                else:
                                    satisfied_trial = True
                                if all(expected_file in files_in_subfolder for expected_file in EXPECTED_FILES):
                                    satisfied_trial = True
                                else:
                                    missing_files += [f for f in EXPECTED_FILES if f not in files_in_subfolder]
                                    session_issues.append(f"Missing {', '.join(missing_files)} in {subfolder_path} for {folder} in {session}.")

                                if satisfied_trial:
                                    valid_folder_count += 1

                    # Update the summary for the user
                    if session == 'session_1':
                        if activity == 'Sit':
                            user_summary['Session 1 Sit Valid Folders'] = valid_folder_count
                        elif activity == 'Walk':
                            user_summary['Session 1 Walk Valid Folders'] = valid_folder_count
                    elif session == 'session_2':
                        if activity == 'Sit':
                            user_summary['Session 2 Sit Valid Folders'] = valid_folder_count
                        elif activity == 'Walk':
                            user_summary['Session 2 Walk Valid Folders'] = valid_folder_count

                    # If no valid folders were found, add an issue entry
                    if valid_folder_count == 0:
                        session_issues.append(f"No valid folders found for {activity} in {session}.")

                # Append session issues to user issues if any
                if session_issues:
                    user_summary['Issues'].extend(session_issues)

            summary.append(user_summary)

    return summary

def write_summary_csv(summary, output_path):
    fieldnames = [
        'User ID',
        'Session 1 Sit Valid Folders',
        'Session 1 Walk Valid Folders',
        'Session 2 Sit Valid Folders',
        'Session 2 Walk Valid Folders',
        'Issues'
    ]

    with open(output_path, 'w', newline='', encoding='utf-8') as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)

        writer.writeheader()
        for user_summary in summary:
            # Join issues into a single string if any, or set to 'No issues found'
            user_summary['Issues'] = '\n'.join(user_summary['Issues']) if user_summary['Issues'] else 'No issues found'
            writer.writerow(user_summary)

# Example usage:
if __name__ == "__main__":
    base_directory = str(os.getenv('SERVER_DATA_PATH'))  # Update with your directory path
    base_directory = str(os.getenv('DATA_PATH'))  # Update with your directory path
    summary_csv_path = 'valid_folders_summary__cleaned.csv'  # Update with desired output path

    summary = count_valid_folders(base_directory)
    write_summary_csv(summary, summary_csv_path)

    # Optionally, print summary to console
    for user in summary:
        print(f"User ID: {user['User ID']}")
        print(f"Session 1 Sit Valid Folders: {user['Session 1 Sit Valid Folders']}, Session 1 Walk Valid Folders: {user['Session 1 Walk Valid Folders']}")
        print(f"Session 2 Sit Valid Folders: {user['Session 2 Sit Valid Folders']}, Session 2 Walk Valid Folders: {user['Session 2 Walk Valid Folders']}")
        if user['Issues'] != 'No issues found':
            print(f"Issues:\n{user['Issues']}\n")
        else:
            print("All checks passed.\n")
