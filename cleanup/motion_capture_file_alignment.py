import os
import re
import shutil
import pandas as pd
from datetime import datetime, timedelta
from itertools import zip_longest
from acceleration_alignment import get_acceleration_alignment

mocap_file = "./data/data_raw/motion_capture_timestamps.csv"


def match_motion_capture_files(accel_file, mocap_filter):
    ###########################
    # 1. Data Loading & Parsing
    ###########################
    def parse_accel_time(ts_str):
        return datetime.strptime(ts_str, "%Y-%m-%d %H:%M:%S")

    def parse_mocap_time(ts_str):
        return datetime.strptime(ts_str.strip(), "%Y-%b-%d %H:%M:%S")

    def extract_session(directory):
        m = re.search(r"session_\s*([0-9]+)", directory, re.IGNORECASE)
        if m:
            return int(m.group(1))
        else:
            # Default to session 1 if no explicit session is found.
            return 1

    # Load Accelerometer Data
    accel_df = pd.read_csv(accel_file)
    accel_df['Timestamp_dt'] = accel_df['Timestamp'].apply(parse_accel_time)
    accel_df = accel_df.sort_values(by='Timestamp_dt', ascending=True)
    accel_df = accel_df.reset_index(drop=True)
    accel_df['Session'] = accel_df['Directory'].apply(extract_session)

    # Load Motion Capture Data
    mocap_df = pd.read_csv(mocap_file)
    mocap_df['Capture_dt'] = mocap_df['Capture Date'].apply(parse_mocap_time)
    mocap_df = mocap_df.sort_values(by='Capture_dt', ascending=True)
    mocap_df = mocap_df.reset_index(drop=True)

    # Apply directory filter to exclude "Cell Young_11-9-20 (E Drive)"
    mocap_df = mocap_df[
        mocap_df["Directory"].str.contains(mocap_filter, case=False, na=False) &
        ~mocap_df["Directory"].str.contains("Cell Young_11-9-20 \\(E Drive\\)", case=False, na=False)
        ]

    # mocap_df = mocap_df[mocap_df["Directory"].str.contains(mocap_filter, case=False, na=False)]


    mocap_data = mocap_df.to_dict(orient='records')

    ###########################
    # 2. Display Data Side by Side for Manual Pairing
    ###########################
    col_width = 150  # Set fixed column width

    accel_list = []
    for idx, row in accel_df.iterrows():
        session_str = f"{idx}: {row['Timestamp_dt']} | {row['Session Duration (seconds)']} | {row['Directory']}"
        accel_list.append(session_str)

    mocap_list = []
    for idx, entry in enumerate(mocap_data):
        mocap_str = f"{idx}: {entry['Capture_dt']} | {entry['File']} | {entry['Directory']}"
        mocap_list.append(mocap_str)

    print("\n--- Available Sessions ---")
    header_left = "Accelerometer Sessions"
    header_right = "Motion Capture Entries"
    print("{:<{width}} | {:<{width}}".format(header_left, header_right, width=col_width))
    print("-" * (col_width * 2 + 3))
    for left, right in zip_longest(accel_list, mocap_list, fillvalue=""):
        print("{:<{width}} | {:<{width}}".format(left, right, width=col_width))

    ###########################
    # 3–7. Matching Process (Loop Until Confirmation)
    ###########################
    first_pass = True
    while True:
        reject_auto = False
        if first_pass:
            print("Trying auto offset of +1 minute")

            def apply_fixed_offset(row):
                return row['Timestamp_dt'] + timedelta(minutes=1)
            accel_df['Adjusted_time'] = accel_df.apply(apply_fixed_offset, axis=1)
        elif not first_pass:
            ###########################
            # 3. Known-Pairs Input & Session-Specific Offsets
            ###########################
            print("\nEnter known matching pairs of indices from the above lists.")
            print("For each pair, input the accelerometer index and the mocap index separated by a comma (e.g., 0,1).")
            print("When done, type 'done'.")

            known_pairs = []
            while True:
                user_input = input("Enter a pair (or 'done'): ").strip()
                if user_input.lower() == 'done':
                    break
                try:
                    accel_index_str, mocap_index_str = user_input.split(',')
                    accel_index = int(accel_index_str.strip())
                    mocap_index = int(mocap_index_str.strip())
                    if accel_index < 0 or accel_index >= len(accel_df):
                        print("Accelerometer index out of range. Please try again.")
                        continue
                    if mocap_index < 0 or mocap_index >= len(mocap_data):
                        print("Motion capture index out of range. Please try again.")
                        continue
                    known_pairs.append((accel_index, mocap_index))
                    print(f"Added pair: accelerometer session {accel_index} <-> mocap entry {mocap_index}")
                except Exception as e:
                    print("Invalid input format. Please enter the indices separated by a comma, e.g., '0,1'.")

            if not known_pairs:
                print("No pairs were entered. Exiting the script.")
                exit()

            # Compute offsets per session.
            session_offsets = {}
            for accel_idx, mocap_idx in known_pairs:
                session = accel_df.iloc[accel_idx]['Session']
                offset = mocap_data[mocap_idx]['Capture_dt'] - accel_df.iloc[accel_idx]['Timestamp_dt']
                session_offsets.setdefault(session, []).append(offset)

            # Ensure that there are at least two offsets for session 1 and two for session 2.
            required_sessions = [1, 2]
            valid = True
            for s in required_sessions:
                if s not in session_offsets or len(session_offsets[s]) < 2:
                    print(f"Error: You must provide at least two known pairs for session {s}.")
                    valid = False
            if not valid:
                print("Please re-enter the known pairs correctly.\n")
                continue  # Restart matching input

            # Average offsets per session.
            avg_offsets = {}
            for session, offsets in session_offsets.items():
                avg_offsets[session] = sum(offsets, timedelta(0)) / len(offsets)
                print(f"Session {session} average offset: {avg_offsets[session]}")

            # Uniformity check.
            uniformity_tolerance = timedelta(seconds=1)
            for session, offsets in session_offsets.items():
                non_uniform = [off for off in offsets if abs(off - avg_offsets[session]) > uniformity_tolerance]
                if non_uniform:
                    print(f"Warning: Offsets for session {session} vary more than {uniformity_tolerance}. Use caution.")
                else:
                    print(f"Session {session} offsets are uniform. You're good to go.")

            ###########################
            # 4. Apply Offsets Per Session & Compute Adjusted Times
            ###########################
            def apply_offset(row):
                session = row['Session']
                if session in avg_offsets:
                    return row['Timestamp_dt'] + avg_offsets[session]
                else:
                    return row['Timestamp_dt']

            accel_df['Adjusted_time'] = accel_df.apply(apply_offset, axis=1)

        ###########################
        # 5. Find Matching Mocap Files (Possibly Multiple Matches)
        ###########################
        matching_tolerance = timedelta(seconds=10)

        def find_matching_mocap(adjusted_time, mocap_entries, tolerance=matching_tolerance):
            matches = []
            for entry in mocap_entries:
                diff = abs(entry['Capture_dt'] - adjusted_time)
                if diff <= tolerance:
                    matches.append(entry)
            return matches

        matching_lists = []
        for idx, row in accel_df.iterrows():
            matches = find_matching_mocap(row['Adjusted_time'], mocap_data)
            matching_lists.append(matches)

        final_matches = []
        for idx, matches in enumerate(matching_lists):
            if not matches:
                final_matches.append(None)
            elif len(matches) == 1:
                final_matches.append(matches[0])
            else:
                # Check for an automatic selection: a match whose directory contains "2024-10-24_new_mocap_data"
                auto_choice = None
                for m in matches:
                    if "2024-10-24_new_mocap_data" in m.get("Directory", ""):
                        auto_choice = m
                        break
                if auto_choice is not None:
                    final_matches.append(auto_choice)
                    print(f"Automatically selected mocap match for accelerometer index {idx} (match directory contains '2024-10-24_new_mocap_data').")
                else:
                    print(f"\nMultiple mocap matches found for accelerometer file {idx}:")
                    print(f"Accel Directory: {accel_df.iloc[idx]['Directory']}")
                    session_duration = accel_df.iloc[idx].get("Session Duration (seconds)", "N/A")
                    print(f"Session Duration: {session_duration}")
                    for i, m in enumerate(matches):
                        print(f"  Option {i}: {m['File']} captured at {m['Capture_dt']}, Directory: {m.get('Directory', 'N/A')}")
                    choice = input("Enter the option number to choose (or 'none' to reject): ").strip()
                    if choice.lower() == 'none':
                        final_matches.append(None)
                    else:
                        try:
                            chosen_index = int(choice)
                            final_matches.append(matches[chosen_index])
                        except Exception as e:
                            print("Invalid input, marking as no match.")
                            final_matches.append(None)

        ###########################
        # 6. Eliminate Duplicates Across Accelerometer Files
        ###########################
        mocap_to_accel = {}
        for idx, match in enumerate(final_matches):
            if match is not None:
                key = (match['File'], match['Capture_dt'])
                mocap_to_accel.setdefault(key, []).append(idx)

        for key, accel_indices in mocap_to_accel.items():
            if len(accel_indices) > 1:
                max_duration = -1
                chosen_index = None
                for i in accel_indices:
                    duration_val = accel_df.iloc[i].get("Session Duration (seconds)", None)
                    try:
                        duration_float = float(duration_val) if duration_val is not None else 0
                    except:
                        duration_float = 0
                    if duration_float > max_duration:
                        max_duration = duration_float
                        chosen_index = i
                for i in accel_indices:
                    if i != chosen_index:
                        final_matches[i] = None
                print(f"Duplicate handling: For mocap file '{key[0]}' captured at {key[1]}, automatically selected accelerometer index {chosen_index} with longest session duration ({max_duration} seconds).")

        accel_df['Matched_Mocap'] = final_matches

        ###########################
        # AUTO CLEANUP: Fix "unknown" Accel Directories Based on Matched MoCap File
        ###########################
        # We'll also keep track of the parent 'unknown' folders we process.
        unknown_folders = set()
        for idx, row in accel_df.iterrows():
            accel_dir = row["Directory"]
            # Check for "unknown" (case-insensitive)
            if "unknown" in accel_dir.lower():
                # Add the parent unknown folder to the set
                unknown_folder = os.path.dirname(accel_dir)
                unknown_folders.add(unknown_folder)
                match = row.get("Matched_Mocap", None)
                if match is not None:
                    mocap_file_str = match["File"]  # e.g., "Cell Young 37 Day 104 walk and type"
                    # Extract the day number
                    day_match = re.search(r"Day\s*(\d+)", mocap_file_str, re.IGNORECASE)
                    # Extract the activity phrase (for one of the known activity patterns)
                    activity_match = re.search(r"(?i)(sit and swipe|sit and type|walk and write|walk and type)", mocap_file_str)
                    if day_match and activity_match:
                        day = int(day_match.group(1))
                        # Determine session: day < 200 -> session_1, otherwise session_2
                        session_num = 1 if day < 200 else 2
                        # Normalize activity: lowercase and replace spaces with underscores
                        activity = activity_match.group(0).lower().replace(" ", "_")
                        # Compute the base directory by stripping away everything after the numeric folder.
                        # For example, given:
                        # './data/mocap_test_data/0364/unknown/12-08-2020_13-13'
                        # the parent directory is './data/mocap_test_data/0364'
                        parent_dir = os.path.dirname(os.path.dirname(accel_dir))
                        # Extract the original subfolder name (e.g. '12-08-2020_13-13')
                        subfolder = os.path.basename(accel_dir)
                        # Build the new directory with the subfolder appended
                        new_dir = os.path.join(parent_dir, f"session_{session_num}", activity, subfolder)
                        # Move the directory if needed.
                        if accel_dir != new_dir and os.path.exists(accel_dir):
                            os.makedirs(os.path.dirname(new_dir), exist_ok=True)
                            shutil.move(accel_dir, new_dir)
                            print(f"Auto cleanup: Moved '{accel_dir}' -> '{new_dir}'")
                            # Update the DataFrame with the new directory
                            accel_df.at[idx, "Directory"] = new_dir
                    else:
                        print(f"Auto cleanup: Could not parse mocap file '{mocap_file_str}' for index {idx}.")

        # After auto-cleanup, check if any "unknown" folders are now empty.
        for folder in unknown_folders:
            if os.path.exists(folder) and not os.listdir(folder):
                os.rmdir(folder)
                print(f"Deleted empty unknown folder: {folder}")


        ###########################
        # 7. Final Matching & Modification Step
        ###########################
        # Loop until the user confirms no further changes are needed.
        while True:
            result_rows = []
            for idx, row in accel_df.iterrows():
                match = row.get('Matched_Mocap', None)
                result_rows.append({
                    "Accel Index": idx,
                    "Accel Timestamp": row["Timestamp_dt"],
                    "Adjusted Timestamp": row.get("Adjusted_time", "N/A"),
                    "Session": row["Session"],
                    "Accel Directory": row["Directory"],
                    "Session Duration": row.get("Session Duration (seconds)", "N/A"),
                    "Mocap File": match["File"] if match else "No match",
                    "Mocap Capture Date": match["Capture_dt"] if match else "No match",
                    "Mocap Directory": match["Directory"] if match else "No match"
                })

            result_df = pd.DataFrame(result_rows)
            print("\n--- Final Matching Results ---")
            print(result_df.to_string(index=False))

            if first_pass:
                print("\nAuto-offset results:")
                modify_input = input("\nAccept auto? (yes/no): ").strip().lower()
                if modify_input not in ["yes", "y"]:
                    first_pass = False
                    reject_auto = True
                    break

            modify_input = input("\nAny changes needed? (yes/no): ").strip().lower()
            if modify_input not in ["yes", "y"]:
                break  # Exit modification loop

            # Prompt user for modifications.
            while True:
                index_input = input("Enter accelerometer index to modify (or type 'done' to finish modifications): ").strip()
                if index_input.lower() == 'done':
                    break

                try:
                    index = int(index_input)
                except ValueError:
                    print("Invalid input. Please enter a valid index number or 'done'.")
                    continue

                if index not in result_df.index:
                    print("Index out of range. Try again.")
                    continue

                print("\nSelect new category for this session:")
                session_types = ['session_1/sit_and_swipe', 'session_1/sit_and_type', 'session_1/walk_and_swipe',
                                 'session_1/walk_and_type', 'session_2/sit_and_swipe', 'session_2/sit_and_type',
                                 'session_2/walk_and_swipe', 'session_2/walk_and_type']
                for i, s_type in enumerate(session_types):
                    print(f"{i}: {s_type}")

                try:
                    selection = int(input("Enter the number corresponding to the new category: ").strip())
                except ValueError:
                    print("Invalid selection. Please try again.")
                    continue

                if selection < 0 or selection >= len(session_types):
                    print("Selection out of range. Try again.")
                    continue

                new_category = session_types[selection]
                old_directory = result_df.at[index, "Accel Directory"]
                # Compute new directory based on the parent of the current directory and preserve the subfolder.
                parent_dir = os.path.dirname(os.path.dirname(os.path.dirname(old_directory)))
                subfolder = os.path.basename(old_directory)
                new_directory = os.path.join(parent_dir, new_category, subfolder)
                if old_directory != new_directory and os.path.exists(old_directory):
                    os.makedirs(os.path.dirname(new_directory), exist_ok=True)
                    shutil.move(old_directory, new_directory)
                    print(f"Moved '{old_directory}' -> '{new_directory}'")
                    accel_df.at[index, "Directory"] = new_directory
                else:
                    print("Directory does not exist or is already in the target location.")

            # End inner modifications loop; reprint updated table.
            print("\nUpdated Matching Results:")

        if reject_auto:
            first_pass = False
            continue
        # Final confirmation before proceeding.
        confirm_proceed = input("\nReady to proceed with these matches? (yes/no): ").strip().lower()
        if confirm_proceed in ["yes", "y"]:
            break
        else:
            print("Restarting modification process.\n")
            # Optionally, restart the entire matching process:
            # return match_motion_capture_files(accel_file, mocap_filter)

    return result_df  # Returning modified DataFrame
