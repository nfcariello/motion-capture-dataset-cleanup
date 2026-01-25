import os
import csv
import dotenv

load_dotenv = dotenv.load_dotenv()

# Expected directory and file structure
EXPECTED_SESSIONS = [('Session 1', 'Session 1 new'), ('Session 2', 'Session 2 new')]
EXPECTED_VALIDATION_FOLDERS = {
    'Sit': ['Sit and Write', 'Sit and Type'],
    'Walk': ['Walk and Write', 'Walk and Type']
}
EXPECTED_FILES = ['Keystrokes.csv', 'Accelerometer.csv', 'Gyroscope.csv']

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
            for session, session_new in EXPECTED_SESSIONS:
                session_path = os.path.join(user_path, session)
                session_new_path = os.path.join(user_path, session_new)

                # Use the correct session path based on what exists
                actual_session_path = session_path if os.path.exists(session_path) else session_new_path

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

                                if all(expected_file in files_in_subfolder for expected_file in EXPECTED_FILES):
                                    valid_folder_count += 1
                                else:
                                    missing_files = [f for f in EXPECTED_FILES if f not in files_in_subfolder]
                                    session_issues.append(f"Missing {', '.join(missing_files)} in {subfolder_path} for {folder} in {session}/{session_new}.")

                    # Update the summary for the user
                    if session == 'Session 1':
                        if activity == 'Sit':
                            user_summary['Session 1 Sit Valid Folders'] = valid_folder_count
                        elif activity == 'Walk':
                            user_summary['Session 1 Walk Valid Folders'] = valid_folder_count
                    elif session == 'Session 2':
                        if activity == 'Sit':
                            user_summary['Session 2 Sit Valid Folders'] = valid_folder_count
                        elif activity == 'Walk':
                            user_summary['Session 2 Walk Valid Folders'] = valid_folder_count

                    # If no valid folders were found, add an issue entry
                    if valid_folder_count == 0:
                        session_issues.append(f"No valid folders found for {activity} in {session}/{session_new}.")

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
    base_directory = str(os.getenv('DATA_PATH'))  # Update with your directory path
    summary_csv_path = 'valid_folders_summary.csv'  # Update with desired output path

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
