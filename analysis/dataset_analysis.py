import os
import csv
import dotenv

load_dotenv = dotenv.load_dotenv()

# Expected directory and file structure
EXPECTED_SESSIONS = [('Session 1', 'Session 1 new'), ('Session 2', 'Session 2 new')]
EXPECTED_MAIN_FOLDERS = ['Sit and Swipe', 'Sit and Write', 'Walk and Swipe', 'Walk and Write', 'z_Motion']
EXPECTED_FILES = ['Accelerometer.csv', 'Gyroscope.csv']
SWIPE_FILE = 'Swipe-Data.csv'
KEYSTROKES_FILE = 'Keystrokes.csv'
Z_MOTION_FILES_COUNT = 6  # Expected number of files in each subfolder of z_Motion

def check_structure(base_dir):
    summary = []

    # Iterate through each user directory
    for user_id in os.listdir(base_dir):
        user_path = os.path.join(base_dir, user_id)

        # Proceed only if it's a directory
        if os.path.isdir(user_path):
            user_summary = {
                'User ID': user_id,
                'Session 1 Found': True,
                'Session 2 Found': True,
                'Session 1 Subfolders Correct': True,
                'Session 2 Subfolders Correct': True,
                'Session 1 Files Correct': True,
                'Session 2 Files Correct': True,
                'Overall Status': 'Pass',
                'Issues Found': '',
                'Recommended Actions': ''
            }

            issues = []  # List to store issues for the current user
            recommended_actions = []  # List to store recommended actions for each issue

            # Check each expected session
            for session, session_new in EXPECTED_SESSIONS:
                session_path = os.path.join(user_path, session)
                session_new_path = os.path.join(user_path, session_new)

                # Check if either the original or new session name exists
                if not os.path.exists(session_path) and not os.path.exists(session_new_path):
                    # Session folder missing
                    user_summary[f'{session} Found'] = False
                    user_summary[f'{session} Subfolders Correct'] = False
                    user_summary[f'{session} Files Correct'] = False
                    user_summary['Overall Status'] = 'Fail'
                    existing_folders = os.listdir(user_path)
                    issues.append(f'Missing {session} directory. '
                                  f'Found folders: {existing_folders}')
                    recommended_actions.append(f'Check if the session was renamed or misplaced.')
                    continue  # Skip to next session

                # Use the correct session path based on what exists
                actual_session_path = session_path if os.path.exists(session_path) else session_new_path

                # Check for expected main folders within the session
                for main_folder in EXPECTED_MAIN_FOLDERS:
                    main_folder_path = os.path.join(actual_session_path, main_folder)

                    if not os.path.exists(main_folder_path):
                        user_summary[f'{session} Subfolders Correct'] = False
                        user_summary['Overall Status'] = 'Fail'
                        existing_folders = os.listdir(actual_session_path)
                        issues.append(
                            f'Missing "{main_folder}" in {session}. '
                            f'Found folders: {existing_folders}'
                        )
                        recommended_actions.append(f'Ensure the "{main_folder}" folder is correctly named and placed in {session}.')
                        continue  # Skip to next main folder

                    # List subfolders in the main folder
                    subfolders = [
                        f for f in os.listdir(main_folder_path)
                        if os.path.isdir(os.path.join(main_folder_path, f))
                    ]

                    # Expected number of subfolders
                    expected_subfolder_count = 6 if main_folder != 'z_Motion' else 4

                    if len(subfolders) < expected_subfolder_count:
                        user_summary[f'{session} Subfolders Correct'] = False
                        user_summary['Overall Status'] = 'Fail'
                        issues.append(
                            f'Expected {expected_subfolder_count} subfolders in "{main_folder}" under {session}, '
                            f'found {len(subfolders)}: {subfolders}'
                        )
                        recommended_actions.append(f'Add the missing subfolders to "{main_folder}" in {session}.')

                    # Check files within each subfolder
                    for subfolder in subfolders:
                        subfolder_path = os.path.join(main_folder_path, subfolder)
                        files_in_subfolder = os.listdir(subfolder_path)

                        # For 'z_Motion', check the file count
                        if main_folder == 'z_Motion':
                            if len(files_in_subfolder) != Z_MOTION_FILES_COUNT:
                                user_summary[f'{session} Files Correct'] = False
                                user_summary['Overall Status'] = 'Fail'
                                issues.append(
                                    f'In "{subfolder}" under "{main_folder}" in {session}, '
                                    f'expected {Z_MOTION_FILES_COUNT} files, found {len(files_in_subfolder)}: {files_in_subfolder}'
                                )
                                recommended_actions.append(f'Add or correct the files in "{subfolder}" under "{main_folder}" in {session}.')
                        else:
                            # Check for SWIPE_FILE or KEYSTROKES_FILE
                            if SWIPE_FILE not in files_in_subfolder and KEYSTROKES_FILE not in files_in_subfolder:
                                user_summary[f'{session} Files Correct'] = False
                                user_summary['Overall Status'] = 'Fail'
                                issues.append(
                                    f'Missing "{SWIPE_FILE}" or "{KEYSTROKES_FILE}" in "{subfolder}" under "{main_folder}" in {session}. '
                                    f'Found files: {files_in_subfolder}'
                                )
                                recommended_actions.append(f'Ensure "{SWIPE_FILE}" or "{KEYSTROKES_FILE}" is present in "{subfolder}" under "{main_folder}" in {session}.')
                            # Check for expected sensor files
                            for expected_file in EXPECTED_FILES:
                                if expected_file not in files_in_subfolder:
                                    user_summary[f'{session} Files Correct'] = False
                                    user_summary['Overall Status'] = 'Fail'
                                    issues.append(
                                        f'Missing "{expected_file}" in "{subfolder}" under "{main_folder}" in {session}. '
                                        f'Found files: {files_in_subfolder}'
                                    )
                                    recommended_actions.append(f'Ensure "{expected_file}" is present in "{subfolder}" under "{main_folder}" in {session}.')

            # Combine all issues into a bulleted list
            user_summary['Issues Found'] = '\n'.join([f'• {issue}' for issue in issues]) if issues else 'No issues found.'
            user_summary['Recommended Actions'] = '\n'.join([f'• {action}' for action in recommended_actions]) if recommended_actions else 'No actions needed.'
            summary.append(user_summary)

    return summary


def write_summary_csv(summary, output_path):
    fieldnames = [
        'User ID',
        'Session 1 Found',
        'Session 2 Found',
        'Session 1 Subfolders Correct',
        'Session 2 Subfolders Correct',
        'Session 1 Files Correct',
        'Session 2 Files Correct',
        'Overall Status',
        'Issues Found',
        'Recommended Actions'
    ]

    with open(output_path, 'w', newline='', encoding='utf-8') as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)

        writer.writeheader()
        for user_summary in summary:
            writer.writerow(user_summary)


# Example usage:
if __name__ == "__main__":
    base_directory = str(os.getenv('DATA_PATH'))  # Update with your directory path
    summary_csv_path = 'summary.csv'  # Update with desired output path

    summary = check_structure(base_directory)
    write_summary_csv(summary, summary_csv_path)

    # Optionally, print summary to console
    for user in summary:
        print(f"\nUser ID: {user['User ID']}, Overall Status: {user['Overall Status']}")
        if user['Issues Found'] != 'No issues found.':
            print(f"Issues:\n{user['Issues Found']}")
            # print(f"Recommended Actions:\n{user['Recommended Actions']}\n")
        else:
            print("All checks passed.\n")
