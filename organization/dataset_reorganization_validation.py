import os
import csv
import dotenv

# Load environment variables from .env file
dotenv.load_dotenv()

# Expected directory and file structure
EXPECTED_SESSIONS = ['session_1', 'session_2']
EXPECTED_MAIN_FOLDERS = ['sit_and_swipe', 'sit_and_type', 'walk_and_swipe', 'walk_and_type']
EXPECTED_FILES = ['accelerometer.csv', 'gyroscope.csv', 'face_tracking_data.csv']
SWIPE_FILE = 'swipe_data.csv'
KEYSTROKES_FILE = 'keystrokes_data.csv'
MOTION_CAPTURE_FILE = 'motion_capture_data__'

def safe_listdir(path):
    """List directory items while ignoring .DS_Store."""
    try:
        items = os.listdir(path)
    except Exception as e:
        items = []
    return [item for item in items if item != '.DS_Store']

def check_structure(base_dir, single_user=False):
    summary = []

    if single_user:
        user_path = base_dir

        # Initialize a flag for file-level (critical) issues.
        critical_failure = False

        # Initialize the user summary fields.
        user_summary = {
            'User ID': os.path.basename(user_path),
            'session_1 Found': True,
            'session_2 Found': True,
            'session_1 Subfolders Correct': True,
            'session_2 Subfolders Correct': True,
            'session_1 Files Correct': True,
            'session_2 Files Correct': True,
            'Overall Status': 'Pass',  # Will change to Fail if a file-level error occurs.
            'Issues Found': '',
            'Recommended Actions': ''
        }

        issues = []  # To store all issues/warnings for this user.
        recommended_actions = []  # To store recommended actions for each issue.

        # ================================================================
        # Level 1: Check user directory contents (folder-level warnings)
        # ================================================================
        items_in_user = safe_listdir(user_path)
        unexpected_user_items = [item for item in items_in_user if item not in EXPECTED_SESSIONS]
        if unexpected_user_items:
            issues.append(f"WARN - Unexpected items in user directory: {unexpected_user_items}")
            recommended_actions.append(f"Consider removing or relocating unexpected items: {unexpected_user_items}")

        # ================================================================
        # Level 2: Process each expected session folder
        # ================================================================
        for session in EXPECTED_SESSIONS:
            session_path = os.path.join(user_path, session)
            if not os.path.exists(session_path):
                user_summary[f'{session} Found'] = False
                user_summary[f'{session} Subfolders Correct'] = False
                user_summary[f'{session} Files Correct'] = False
                issues.append(f"WARN - Missing {session} directory. Found: {items_in_user}")
                recommended_actions.append("Check if the session folder was renamed or misplaced.")
                # Skip further checks for this session.
                continue

            # Check that the session folder contains only the expected main folders.
            items_in_session = safe_listdir(session_path)
            unexpected_session_items = [item for item in items_in_session if item not in EXPECTED_MAIN_FOLDERS]
            if unexpected_session_items:
                issues.append(f"WARN - Unexpected items in {session} directory: {unexpected_session_items}")
                recommended_actions.append(
                    f"Consider removing or relocating unexpected items in {session}: {unexpected_session_items}")

            # ================================================================
            # Level 3: Process each expected main folder within the session
            # ================================================================
            for main_folder in EXPECTED_MAIN_FOLDERS:
                main_folder_path = os.path.join(session_path, main_folder)
                if not os.path.exists(main_folder_path):
                    user_summary[f'{session} Subfolders Correct'] = False
                    existing_folders = safe_listdir(session_path)
                    issues.append(f"WARN - Missing main folder '{main_folder}' in {session}. Found: {existing_folders}")
                    recommended_actions.append(
                        f"Ensure the folder '{main_folder}' is correctly named and placed in {session}.")
                    continue

                # At the main folder level, only subfolders should exist.
                items_in_main = safe_listdir(main_folder_path)
                unexpected_in_main = [item for item in items_in_main if
                                      not os.path.isdir(os.path.join(main_folder_path, item))]
                if unexpected_in_main:
                    issues.append(f"WARN - Unexpected files in '{main_folder}' in {session}: {unexpected_in_main}")
                    recommended_actions.append(
                        f"Remove files from '{main_folder}' in {session}; only subfolders are expected.")

                # Check subfolder count.
                subfolders = [f for f in items_in_main if os.path.isdir(os.path.join(main_folder_path, f))]
                expected_subfolder_count = get_expected_subfolder_count(os.path.basename(base_dir), main_folder, session)
                if len(subfolders) != expected_subfolder_count:
                    user_summary[f'{session} Subfolders Correct'] = False
                    issues.append(
                        f"WARN - In '{main_folder}' under {session}, expected {expected_subfolder_count} subfolders, found {len(subfolders)}: {subfolders}"
                    )
                    recommended_actions.append(
                        f"Adjust subfolder count in '{main_folder}' under {session} to {expected_subfolder_count}."
                    )

                # ================================================================
                # Level 4: Process each subfolder within the main folder (file-level checks)
                # ================================================================
                for subfolder in subfolders:
                    subfolder_path = os.path.join(main_folder_path, subfolder)
                    files_in_subfolder = safe_listdir(subfolder_path)

                    # Determine the expected sensor file based on the main folder type.
                    if "swipe" in main_folder:
                        expected_sensor_file = SWIPE_FILE
                    elif "type" in main_folder:
                        expected_sensor_file = KEYSTROKES_FILE
                    else:
                        expected_sensor_file = None

                    # Build the allowed set of files.
                    allowed_files = {'accelerometer.csv', 'gyroscope.csv'}
                    if expected_sensor_file:
                        allowed_files.add(expected_sensor_file)
                    allowed_files.add('face_tracking_data.csv')  # Optional, will warn if missing

                    # Identify any motion capture files (prefix match).
                    motion_capture_files = [f for f in files_in_subfolder if f.startswith(MOTION_CAPTURE_FILE)]

                    # Identify any files not in the allowed set (ignoring motion capture files).
                    unexpected_files = []
                    for file in files_in_subfolder:
                        if file in allowed_files:
                            continue
                        elif file.startswith(MOTION_CAPTURE_FILE):
                            continue
                        else:
                            unexpected_files.append(file)
                    if unexpected_files:
                        user_summary[f'{session} Files Correct'] = False
                        critical_failure = True
                        issues.append(
                            f"Unexpected files in '{subfolder}' under '{main_folder}' in {session}: {unexpected_files}"
                        )
                        recommended_actions.append(
                            f"Remove unexpected files from '{subfolder}' under '{main_folder}' in {session}."
                        )

                    # Check that the correct sensor file is present.
                    sensor_files = [f for f in files_in_subfolder if f in {SWIPE_FILE, KEYSTROKES_FILE}]
                    if expected_sensor_file not in sensor_files:
                        user_summary[f'{session} Files Correct'] = False
                        critical_failure = True
                        issues.append(
                            f"Missing expected sensor file '{expected_sensor_file}' in '{subfolder}' under '{main_folder}' in {session}. Found sensor files: {sensor_files}"
                        )
                        recommended_actions.append(
                            f"Add the file '{expected_sensor_file}' to '{subfolder}' under '{main_folder}' in {session}."
                        )
                    if len(sensor_files) > 1:
                        user_summary[f'{session} Files Correct'] = False
                        critical_failure = True
                        issues.append(
                            f"Multiple sensor files found in '{subfolder}' under '{main_folder}' in {session}: {sensor_files}. Only '{expected_sensor_file}' is expected."
                        )
                        recommended_actions.append(
                            f"Remove extra sensor file(s) from '{subfolder}' under '{main_folder}' in {session}."
                        )

                    # Check for accelerometer.csv and gyroscope.csv.
                    for expected_file in ['accelerometer.csv', 'gyroscope.csv']:
                        if expected_file not in files_in_subfolder:
                            user_summary[f'{session} Files Correct'] = False
                            critical_failure = True
                            issues.append(
                                f"Missing '{expected_file}' in '{subfolder}' under '{main_folder}' in {session}. Found files: {files_in_subfolder}"
                            )
                            recommended_actions.append(
                                f"Add '{expected_file}' to '{subfolder}' under '{main_folder}' in {session}."
                            )

                    # Warn if face_tracking_data.csv is missing (file-level warning only).
                    if 'face_tracking_data.csv' not in files_in_subfolder:
                        issues.append(
                            f"WARN - Missing 'face_tracking_data.csv' in '{subfolder}' under '{main_folder}' in {session}."
                        )

                    # Check that exactly one motion capture file is present.
                    if len(motion_capture_files) != 1:
                        user_summary[f'{session} Files Correct'] = False
                        critical_failure = True
                        issues.append(
                            f"In '{subfolder}' under '{main_folder}' in {session}, expected exactly 1 motion capture file (starting with '{MOTION_CAPTURE_FILE}'), found {len(motion_capture_files)}: {motion_capture_files}"
                        )
                        recommended_actions.append(
                            f"Ensure exactly one motion capture file is present in '{subfolder}' under '{main_folder}' in {session}."
                        )

        # Set overall status based on file-level (critical) errors.
        user_summary['Overall Status'] = 'Fail' if critical_failure else 'Pass'
        user_summary['Issues Found'] = '\n'.join([f'• {issue}' for issue in issues]) if issues else 'No issues found.'
        user_summary['Recommended Actions'] = '\n'.join(
            [f'• {action}' for action in recommended_actions]) if recommended_actions else 'No actions needed.'
        summary.append(user_summary)
    # Iterate through each user directory
    for user_id in safe_listdir(base_dir):
        user_path = os.path.join(base_dir, user_id)
        if not os.path.isdir(user_path):
            continue

        # Initialize a flag for file-level (critical) issues.
        critical_failure = False

        # Initialize the user summary fields.
        user_summary = {
            'User ID': user_id,
            'session_1 Found': True,
            'session_2 Found': True,
            'session_1 Subfolders Correct': True,
            'session_2 Subfolders Correct': True,
            'session_1 Files Correct': True,
            'session_2 Files Correct': True,
            'Overall Status': 'Pass',  # Will change to Fail if a file-level error occurs.
            'Issues Found': '',
            'Recommended Actions': ''
        }

        issues = []             # To store all issues/warnings for this user.
        recommended_actions = []  # To store recommended actions for each issue.

        # ================================================================
        # Level 1: Check user directory contents (folder-level warnings)
        # ================================================================
        items_in_user = safe_listdir(user_path)
        unexpected_user_items = [item for item in items_in_user if item not in EXPECTED_SESSIONS]
        if unexpected_user_items:
            issues.append(f"WARN - Unexpected items in user directory: {unexpected_user_items}")
            recommended_actions.append(f"Consider removing or relocating unexpected items: {unexpected_user_items}")

        # ================================================================
        # Level 2: Process each expected session folder
        # ================================================================
        for session in EXPECTED_SESSIONS:
            session_path = os.path.join(user_path, session)
            if not os.path.exists(session_path):
                user_summary[f'{session} Found'] = False
                user_summary[f'{session} Subfolders Correct'] = False
                user_summary[f'{session} Files Correct'] = False
                issues.append(f"WARN - Missing {session} directory. Found: {items_in_user}")
                recommended_actions.append("Check if the session folder was renamed or misplaced.")
                # Skip further checks for this session.
                continue

            # Check that the session folder contains only the expected main folders.
            items_in_session = safe_listdir(session_path)
            unexpected_session_items = [item for item in items_in_session if item not in EXPECTED_MAIN_FOLDERS]
            if unexpected_session_items:
                issues.append(f"WARN - Unexpected items in {session} directory: {unexpected_session_items}")
                recommended_actions.append(f"Consider removing or relocating unexpected items in {session}: {unexpected_session_items}")

            # ================================================================
            # Level 3: Process each expected main folder within the session
            # ================================================================
            for main_folder in EXPECTED_MAIN_FOLDERS:
                main_folder_path = os.path.join(session_path, main_folder)
                if not os.path.exists(main_folder_path):
                    user_summary[f'{session} Subfolders Correct'] = False
                    existing_folders = safe_listdir(session_path)
                    issues.append(f"WARN - Missing main folder '{main_folder}' in {session}. Found: {existing_folders}")
                    recommended_actions.append(f"Ensure the folder '{main_folder}' is correctly named and placed in {session}.")
                    continue

                # At the main folder level, only subfolders should exist.
                items_in_main = safe_listdir(main_folder_path)
                unexpected_in_main = [item for item in items_in_main if not os.path.isdir(os.path.join(main_folder_path, item))]
                if unexpected_in_main:
                    issues.append(f"WARN - Unexpected files in '{main_folder}' in {session}: {unexpected_in_main}")
                    recommended_actions.append(f"Remove files from '{main_folder}' in {session}; only subfolders are expected.")

                # Check subfolder count.
                subfolders = [f for f in items_in_main if os.path.isdir(os.path.join(main_folder_path, f))]
                expected_subfolder_count = get_expected_subfolder_count(user_id, main_folder, session)
                if len(subfolders) != expected_subfolder_count:
                    user_summary[f'{session} Subfolders Correct'] = False
                    issues.append(
                        f"WARN - In '{main_folder}' under {session}, expected {expected_subfolder_count} subfolders, found {len(subfolders)}: {subfolders}"
                    )
                    recommended_actions.append(
                        f"Adjust subfolder count in '{main_folder}' under {session} to {expected_subfolder_count}."
                    )

                # ================================================================
                # Level 4: Process each subfolder within the main folder (file-level checks)
                # ================================================================
                for subfolder in subfolders:
                    subfolder_path = os.path.join(main_folder_path, subfolder)
                    files_in_subfolder = safe_listdir(subfolder_path)

                    # Determine the expected sensor file based on the main folder type.
                    if "swipe" in main_folder:
                        expected_sensor_file = SWIPE_FILE
                    elif "type" in main_folder:
                        expected_sensor_file = KEYSTROKES_FILE
                    else:
                        expected_sensor_file = None

                    # Build the allowed set of files.
                    allowed_files = {'accelerometer.csv', 'gyroscope.csv'}
                    if expected_sensor_file:
                        allowed_files.add(expected_sensor_file)
                    allowed_files.add('face_tracking_data.csv')  # Optional, will warn if missing

                    # Identify any motion capture files (prefix match).
                    motion_capture_files = [f for f in files_in_subfolder if f.startswith(MOTION_CAPTURE_FILE)]

                    # Identify any files not in the allowed set (ignoring motion capture files).
                    unexpected_files = []
                    for file in files_in_subfolder:
                        if file in allowed_files:
                            continue
                        elif file.startswith(MOTION_CAPTURE_FILE):
                            continue
                        else:
                            unexpected_files.append(file)
                    if unexpected_files:
                        user_summary[f'{session} Files Correct'] = False
                        critical_failure = True
                        issues.append(
                            f"Unexpected files in '{subfolder}' under '{main_folder}' in {session}: {unexpected_files}"
                        )
                        recommended_actions.append(
                            f"Remove unexpected files from '{subfolder}' under '{main_folder}' in {session}."
                        )

                    # Check that the correct sensor file is present.
                    sensor_files = [f for f in files_in_subfolder if f in {SWIPE_FILE, KEYSTROKES_FILE}]
                    if expected_sensor_file not in sensor_files:
                        user_summary[f'{session} Files Correct'] = False
                        critical_failure = True
                        issues.append(
                            f"Missing expected sensor file '{expected_sensor_file}' in '{subfolder}' under '{main_folder}' in {session}. Found sensor files: {sensor_files}"
                        )
                        recommended_actions.append(
                            f"Add the file '{expected_sensor_file}' to '{subfolder}' under '{main_folder}' in {session}."
                        )
                    if len(sensor_files) > 1:
                        user_summary[f'{session} Files Correct'] = False
                        critical_failure = True
                        issues.append(
                            f"Multiple sensor files found in '{subfolder}' under '{main_folder}' in {session}: {sensor_files}. Only '{expected_sensor_file}' is expected."
                        )
                        recommended_actions.append(
                            f"Remove extra sensor file(s) from '{subfolder}' under '{main_folder}' in {session}."
                        )

                    # Check for accelerometer.csv and gyroscope.csv.
                    for expected_file in ['accelerometer.csv', 'gyroscope.csv']:
                        if expected_file not in files_in_subfolder:
                            user_summary[f'{session} Files Correct'] = False
                            critical_failure = True
                            issues.append(
                                f"Missing '{expected_file}' in '{subfolder}' under '{main_folder}' in {session}. Found files: {files_in_subfolder}"
                            )
                            recommended_actions.append(
                                f"Add '{expected_file}' to '{subfolder}' under '{main_folder}' in {session}."
                            )

                    # Warn if face_tracking_data.csv is missing (file-level warning only).
                    if 'face_tracking_data.csv' not in files_in_subfolder:
                        issues.append(
                            f"WARN - Missing 'face_tracking_data.csv' in '{subfolder}' under '{main_folder}' in {session}."
                        )

                    # Check that exactly one motion capture file is present.
                    if len(motion_capture_files) != 1:
                        user_summary[f'{session} Files Correct'] = False
                        critical_failure = True
                        issues.append(
                            f"In '{subfolder}' under '{main_folder}' in {session}, expected exactly 1 motion capture file (starting with '{MOTION_CAPTURE_FILE}'), found {len(motion_capture_files)}: {motion_capture_files}"
                        )
                        recommended_actions.append(
                            f"Ensure exactly one motion capture file is present in '{subfolder}' under '{main_folder}' in {session}."
                        )

        # Set overall status based on file-level (critical) errors.
        user_summary['Overall Status'] = 'Fail' if critical_failure else 'Pass'
        user_summary['Issues Found'] = '\n'.join([f'• {issue}' for issue in issues]) if issues else 'No issues found.'
        user_summary['Recommended Actions'] = '\n'.join([f'• {action}' for action in recommended_actions]) if recommended_actions else 'No actions needed.'
        summary.append(user_summary)

    return summary

def write_summary_csv(summary, output_path):
    fieldnames = [
        'User ID',
        'session_1 Found',
        'session_2 Found',
        'session_1 Subfolders Correct',
        'session_2 Subfolders Correct',
        'session_1 Files Correct',
        'session_2 Files Correct',
        'Overall Status',
        'Issues Found',
        'Recommended Actions'
    ]
    with open(output_path, 'w', newline='', encoding='utf-8') as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writeheader()
        for user_summary in summary:
            writer.writerow(user_summary)

def get_expected_subfolder_count(user_id, main_folder, session):
    """
    Reads the valid_folders_summary.csv file to determine the expected number of subfolders for a given user,
    main folder, and session.
    """
    valid_folders_summary_path = '../dataset_analysis/valid_folders_summary.csv'
    with open(valid_folders_summary_path, 'r', newline='', encoding='utf-8') as csvfile:
        reader = csv.DictReader(csvfile)
        # Remove leading zeros from user_id for matching.
        user_id = str(int(user_id))
        for row in reader:
            if row['User ID'] == user_id:
                if main_folder == 'sit_and_swipe':
                    return 0
                elif main_folder == 'sit_and_type':
                    if session == 'session_1':
                        return int(row['Session 1 Sit Valid Folders'])
                    elif session == 'session_2':
                        return int(row['Session 2 Sit Valid Folders'])
                    return int(row['Session 1 Sit Valid Folders'])
                elif main_folder == 'walk_and_swipe':
                    return 0
                elif main_folder == 'walk_and_type':
                    if session == 'session_1':
                        return int(row['Session 1 Walk Valid Folders'])
                    elif session == 'session_2':
                        return int(row['Session 2 Walk Valid Folders'])
                    return int(row['Session 1 Walk Valid Folders'])
    # If no matching row is found, return 0 as a safe default.
    return 0

# ================================================================
# Example usage:
# ================================================================
if __name__ == "__main__":
    # Set the base directory (from environment variable DATA_PATH)
    base_directory = str(os.getenv('DATA_PATH'))  # Update with your directory path if necessary
    summary_csv_path = 'summary.csv'  # Desired output CSV path

    summary = check_structure(base_directory)
    write_summary_csv(summary, summary_csv_path)

    # Optionally, print the summary to the console
    for user in summary:
        print(f"\nUser ID: {user['User ID']}, Overall Status: {user['Overall Status']}")
        if user['Issues Found'] != 'No issues found.':
            print(f"Issues:\n{user['Issues Found']}")
        else:
            print("All checks passed.\n")
