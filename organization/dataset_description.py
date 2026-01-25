import os
import csv
import dotenv

# Load environment variables
load_dotenv = dotenv.load_dotenv()

# Expected directory and file structure
EXPECTED_SESSIONS = ['session_1', 'session_2']
EXPECTED_MAIN_FOLDERS = ['sit_and_swipe', 'sit_and_type', 'walk_and_swipe', 'walk_and_type']

# Function to validate structure and count trials
def check_structure_and_describe(base_dir):
    summary = []
    description = []

    # Iterate through each user directory
    for user_id in os.listdir(base_dir):
        user_path = os.path.join(base_dir, user_id)

        if os.path.isdir(user_path):
            user_summary = {
                'User ID': user_id,
                'session_1 Found': True,
                'session_2 Found': True,
                'session_1 Subfolders Correct': True,
                'session_2 Subfolders Correct': True,
                'Overall Status': 'Pass',
                'Issues Found': '',
                'Recommended Actions': ''
            }
            user_description = {
                'User ID': user_id
            }

            issues = []
            recommended_actions = []

            # Check each expected session
            for session in EXPECTED_SESSIONS:
                session_path = os.path.join(user_path, session)
                session_trials = {folder: 0 for folder in EXPECTED_MAIN_FOLDERS}

                if not os.path.exists(session_path):
                    # Session folder missing
                    user_summary[f'{session} Found'] = False
                    user_summary[f'{session} Subfolders Correct'] = False
                    user_summary['Overall Status'] = 'Fail'
                    issues.append(f'Missing {session} directory.')
                    recommended_actions.append(f'Ensure the {session} directory exists.')
                    user_description[f'{session} Total Trials'] = 0
                    for folder in EXPECTED_MAIN_FOLDERS:
                        user_description[f'{session} {folder.replace("_", " ").capitalize()} Trials'] = 0
                    continue

                # Check each main folder
                for main_folder in EXPECTED_MAIN_FOLDERS:
                    main_folder_path = os.path.join(session_path, main_folder)

                    if not os.path.exists(main_folder_path):
                        user_summary[f'{session} Subfolders Correct'] = False
                        user_summary['Overall Status'] = 'Fail'
                        issues.append(f'Missing {main_folder} in {session}.')
                        recommended_actions.append(f'Ensure the {main_folder} folder exists in {session}.')
                        user_description[f'{session} {main_folder.replace("_", " ").capitalize()} Trials'] = 0
                    else:
                        # Count trials as subfolders in the main folder
                        trials = [
                            f for f in os.listdir(main_folder_path)
                            if os.path.isdir(os.path.join(main_folder_path, f))
                        ]
                        session_trials[main_folder] = len(trials)
                        user_description[f'{session} {main_folder.replace("_", " ").capitalize()} Trials'] = len(trials)

                # Summarize total trials for the session
                user_description[f'{session} Total Trials'] = sum(session_trials.values())

            # Combine issues and actions
            user_summary['Issues Found'] = '\n'.join([f'\u2022 {issue}' for issue in issues]) if issues else 'No issues found.'
            user_summary['Recommended Actions'] = '\n'.join([f'\u2022 {action}' for action in recommended_actions]) if recommended_actions else 'No actions needed.'
            summary.append(user_summary)
            description.append(user_description)

    return summary, description

# Write validation summary to CSV
def write_summary_csv(summary, output_path):
    fieldnames = [
        'User ID',
        'session_1 Found',
        'session_2 Found',
        'session_1 Subfolders Correct',
        'session_2 Subfolders Correct',
        'Overall Status',
        'Issues Found',
        'Recommended Actions'
    ]

    with open(output_path, 'w', newline='', encoding='utf-8') as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writeheader()
        for user_summary in summary:
            writer.writerow(user_summary)

# Write dataset description to CSV
def write_description_csv(description, output_path):
    # Dynamically create fieldnames based on the first record
    fieldnames = ['User ID']
    if description:
        fieldnames.extend([key for key in description[0] if key != 'User ID'])

    with open(output_path, 'w', newline='', encoding='utf-8') as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writeheader()
        for user_description in description:
            writer.writerow(user_description)

# Example usage
if __name__ == "__main__":
    # base_directory = str(os.getenv('SERVER_DATA_PATH'))  # Update with your directory path
    base_directory = str(os.getenv('DATA_PATH'))  # Update with your directory path
    summary_csv_path = 'summary.csv'  # Path for validation summary
    description_csv_path = 'local_data_description.csv'  # Path for dataset description

    summary, description = check_structure_and_describe(base_directory)
    write_summary_csv(summary, summary_csv_path)
    write_description_csv(description, description_csv_path)

    print("Validation summary and dataset description have been written to CSV files.")