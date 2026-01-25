import os
import csv
from datetime import datetime

def traverse_and_extract(base_dir, output_csv):
    results = []

    for root, dirs, files in os.walk(base_dir):
        # Check if it's a final subfolder by ensuring it has no subdirectories
        if not dirs and "accelerometer.csv" in files:
            acc_file_path = os.path.join(root, "accelerometer.csv")
            try:
                with open(acc_file_path, "r") as f:
                    reader = csv.reader(f)
                    first_epoch = None
                    last_epoch = None
                    for row in reader:
                        try:
                            # Attempt to parse the first column as an epoch time
                            epoch_time = float(row[0])
                            if epoch_time > 1e10:  # Likely in milliseconds, convert to seconds
                                epoch_time /= 1000

                            # Set the first epoch time
                            if first_epoch is None:
                                first_epoch = epoch_time

                            # Continuously update the last epoch time
                            last_epoch = epoch_time
                        except ValueError:
                            # Continue trying next rows if conversion fails
                            continue

                    if first_epoch is not None and last_epoch is not None:
                        # Calculate session duration
                        session_duration = last_epoch - first_epoch
                        timestamp = datetime.fromtimestamp(first_epoch).strftime("%Y-%m-%d %H:%M:%S")

                        # Append results with session duration
                        results.append([timestamp, root, session_duration])
            except Exception as e:
                print(f"Error processing file {acc_file_path}: {e}")

    # Write results to the output CSV
    with open(output_csv, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["Timestamp", "Directory", "Session Duration (seconds)"])
        writer.writerows(results)

    print(f"Results saved to {output_csv}")