import os
import csv
from datetime import datetime
import pandas as pd
from Code.dataset_cleanup_operation.copy_raw_files_to_clean import convert_folder_name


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
                session_duration = last_epoch - first_epoch
                first_timestamp = datetime.fromtimestamp(first_epoch).strftime("%Y-%m-%d %H:%M:%S")
                return first_epoch, first_timestamp, session_duration
    except Exception as e:
        print(f"Error processing {accelerometer_path}: {e}")
    return None, None, None


def process_directories(base_dir, user_id):
    """Find directories and extract relevant information."""
    try:
        matching_dirs = pd.read_csv(f"{base_dir}output_{user_id}.csv")
    except FileNotFoundError:
        print(f"Error: The file {base_dir}output_{user_id}.csv does not exist.")
        print("Please ensure you have run the ./search.sh [user_id] command first.")
        exit(-1)
    results = []

    for _, row in matching_dirs.iterrows():
        dir_path = row['Path']
        dir_path = dir_path.replace("/home/$USER/", "/path/to/your/Library/Application Support/Mountain Duck/Volumes.noindex/public.rack3.bignet.work – SFTP.localized/")
        dir_name = os.path.basename(dir_path)
        acc_file_path = os.path.join(dir_path, "Accelerometer.csv")
        cleaned_name = convert_folder_name(dir_name)

        if os.path.exists(acc_file_path):
            first_epoch, first_timestamp, session_duration = extract_epoch_time(acc_file_path)
            results.append([dir_path, cleaned_name, first_timestamp, session_duration])


    df = pd.DataFrame(results, columns=["Path", "Accel Directory", "First Epoch Timestamp", "Session Duration"])

    # Sort by Epoch Time in Ascending Order
    df = df.sort_values(by="First Epoch Timestamp", ascending=True, na_position='last')

    # De-duplicate the DataFrame
    df = df.drop_duplicates(subset=["First Epoch Timestamp", "Session Duration", "Accel Directory"])

    return df


def search_server(accel_timestamp_file, user_id):
    """Search the server for matching directories."""

    base_dir = '/path/to/your/Library/Application Support/Mountain Duck/Volumes.noindex/public.rack3.bignet.work – SFTP.localized/'
    df2 = process_directories(base_dir, user_id)

    # Read the accelerometer timestamp file into df1
    df1 = pd.read_csv(accel_timestamp_file)
    df1 = df1.rename(columns={"Directory": "Accel Directory"})
    df1 = df1.rename(columns={"Timestamp": "Accel Timestamp"})

    df1["Accel Directory"] = df1["Accel Directory"].apply(lambda x: convert_folder_name(os.path.basename(x)))

    # Merge the two DataFrames on the "Accel Directory" column using an outer join
    merged_df = pd.merge(df1, df2, on="Accel Directory", how="outer", indicator=True)

    # Filter the merged DataFrame to find rows where the "Accel Directory" exists in df2 but not in df1
    missing_in_df1 = merged_df[merged_df['_merge'] == 'right_only']

    # Drop the merge indicator column
    missing_in_df1 = missing_in_df1.drop(columns=['_merge'])

    print(missing_in_df1.to_string(index=False))  # Pretty print the DataFrame

    return missing_in_df1
