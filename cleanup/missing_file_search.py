import os
import csv
import pandas as pd
from datetime import datetime
import re


def extract_folder_time(folder_name):
    """Extracts timestamp from folder name formatted as MM-DD-YYYY_HH-MM."""
    try:
        return datetime.strptime(folder_name, "%m-%d-%Y_%H-%M")
    except ValueError:
        return None


def extract_epoch_time(accelerometer_path):
    """Extracts the first and last epoch times from accelerometer.csv."""
    try:
        with open(accelerometer_path, "r") as f:
            reader = csv.reader(f)
            first_epoch, last_epoch = None, None
            for row in reader:
                try:
                    epoch_time = float(row[0])
                    if epoch_time > 1e10:  # Convert ms to seconds if needed
                        epoch_time /= 1000
                    if first_epoch is None:
                        first_epoch = epoch_time
                    last_epoch = epoch_time
                except ValueError:
                    continue
            if first_epoch and last_epoch:
                first_timestamp = datetime.fromtimestamp(first_epoch).strftime("%Y-%m-%d %H:%M:%S")
                return first_timestamp, last_epoch, last_epoch - first_epoch
    except Exception as e:
        print(f"Error processing {accelerometer_path}: {e}")
    return None, None, None


def traverse_directory(base_dir):
    """Traverse the given user directory and extract relevant trial data."""
    results = []

    for session in ["session_1", "session_2"]:
        session_path = os.path.join(base_dir, session)
        if not os.path.exists(session_path):
            continue

        for trial_type in ["sit_and_type", "walk_and_type", "sit_and_swipe", "walk_and_swipe"]:
            trial_type_path = os.path.join(session_path, trial_type)
            if not os.path.exists(trial_type_path):
                continue

            for trial_folder in os.listdir(trial_type_path):
                trial_path = os.path.join(trial_type_path, trial_folder)
                if not os.path.isdir(trial_path):
                    continue

                folder_time = extract_folder_time(trial_folder)
                if folder_time is None:
                    continue

                acc_file_path = os.path.join(trial_path, "accelerometer.csv")
                first_timestamp, last_epoch, duration = extract_epoch_time(acc_file_path) if os.path.exists(
                    acc_file_path) else (None, None, None)

                results.append([
                    trial_folder,
                    first_timestamp if first_timestamp else "Missing",
                    folder_time.strftime("%Y-%m-%d %H:%M:%S"),
                    session,
                    trial_type,
                    duration if duration is not None else "Missing"
                ])

    df = pd.DataFrame(results,
                      columns=["Directory Name", "Epoch Time", "Folder Time", "Session", "Type", "Trial Duration"])

    df = df.sort_values(by="Epoch Time", ascending=True, na_position='last')
    df = df.reset_index(drop=True)
    print(df.to_string(index=False))  # Pretty print the DataFrame
    return df


# Example usage
base_directory = "./data/mocap_test_data/0307"  # Update with actual path
df = traverse_directory(base_directory)
df.to_csv("missing_file_search.csv", index=False)