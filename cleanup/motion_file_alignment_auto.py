accel_file = "./data/data_raw/1420_accel_timestamps.csv"
mocap_file = "./data/data_raw/older_motion_capture_timestamps.csv"

import os
import re
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from itertools import zip_longest

#######################################
# 1. Data Loading & Parsing
#######################################

def parse_accel_time(ts_str):
    # Example format: "2022-Mar-23 19:52:09"
    return datetime.strptime(ts_str.strip(), "%Y-%b-%d %H:%M:%S")

def parse_mocap_time(ts_str):
    # Example format: "2022-Jun-29 09:44:44"
    return datetime.strptime(ts_str.strip(), "%Y-%b-%d %H:%M:%S")

def extract_session(directory):
    # Look for "Session 1", "Session2", etc. (case-insensitive)
    m = re.search(r"Session\s*([0-9]+)", directory, re.IGNORECASE)
    if m:
        return int(m.group(1))
    else:
        return 1

# --- Load Accelerometer Data ---
# accel_file = "accelerometer.csv"  # Assumes comma-separated file
accel_df = pd.read_csv(accel_file)
accel_df['Timestamp_dt'] = accel_df['Timestamp'].apply(parse_accel_time)
accel_df['Session'] = accel_df['Directory'].apply(extract_session)

# --- Load Motion Capture Data ---
# mocap_file = "mocap.csv"  # Assumes comma-separated file
mocap_df = pd.read_csv(mocap_file)
mocap_df['Capture_dt'] = mocap_df['Capture Date'].apply(parse_mocap_time)
# Filter mocap rows by a manual text filter (e.g., Directory contains "Older 20")
mocap_filter = "Older 20"
mocap_df = mocap_df[mocap_df["Directory"].str.contains(mocap_filter, case=False, na=False)]
mocap_df['Session'] = mocap_df['Directory'].apply(extract_session)
# Convert mocap_df to a list of dictionaries for later matching.
mocap_data = mocap_df.to_dict(orient='records')

#######################################
# 2. Display Data Side by Side for Reference
#######################################

col_width = 200  # Wide columns for readability

accel_list = []
for idx, row in accel_df.iterrows():
    accel_list.append(f"{idx}: {row['Timestamp_dt']} | {row['Directory']}")

mocap_list = []
for idx, entry in enumerate(mocap_data):
    mocap_list.append(f"{idx}: {entry['Capture_dt']} | {entry['File']}")

print("\n--- Available Sessions ---")
header_left = "Accelerometer Sessions"
header_right = "Motion Capture Entries"
print("{:<{width}} | {:<{width}}".format(header_left, header_right, width=col_width))
print("-" * (col_width * 2 + 3))
for left, right in zip_longest(accel_list, mocap_list, fillvalue=""):
    print("{:<{width}} | {:<{width}}".format(left, right, width=col_width))

#######################################
# 3. Positional Grid Search for Best Offset per Session
#######################################

def best_offset_by_alignment(accel_times, mocap_times, tolerance=timedelta(seconds=5), max_shift=10):
    """
    Given two sorted lists (accel_times and mocap_times) for one session,
    try different positional alignments by shifting the mocap list relative to accel.
    For each candidate shift (an integer between -max_shift and +max_shift):
      - Compute candidate offset = median( mocap[i+shift] - accel[i] ) over the overlapping indices.
      - Then, apply this candidate offset to all accel times and count how many adjusted times have
        a corresponding mocap time within the tolerance.
    Return the candidate (offset, number of matches, average error, shift) that yields the maximum matches.
    If no candidate produces any matches, return None.
    """
    best_matches = -1
    best_offset = None
    best_avg_error = None
    best_shift = None
    N = len(accel_times)
    M = len(mocap_times)
    for shift in range(-max_shift, max_shift + 1):
        differences = []
        # Determine overlapping index range based on shift.
        if shift >= 0:
            n_pairs = min(N, M - shift)
            if n_pairs <= 0:
                continue
            for i in range(n_pairs):
                diff = (mocap_times[i + shift] - accel_times[i]).total_seconds()
                differences.append(diff)
        else:
            n_pairs = min(N + shift, M)  # shift is negative
            if n_pairs <= 0:
                continue
            for i in range(n_pairs):
                # When shift is negative, align accel_times[i - shift] with mocap_times[i]
                diff = (mocap_times[i] - accel_times[i - shift]).total_seconds()
                differences.append(diff)
        if not differences:
            continue
        candidate_offset = timedelta(seconds=np.median(differences))
        # Now count matches when applying candidate_offset to all accel_times.
        matches = 0
        errors = []
        for a in accel_times:
            adjusted = a + candidate_offset
            # Because both lists are sorted, we can use a simple linear search.
            dists = [abs((m - adjusted).total_seconds()) for m in mocap_times]
            if dists and min(dists) <= tolerance.total_seconds():
                matches += 1
                errors.append(min(dists))
        # Discard candidates that yield 0 matches.
        if matches == 0:
            continue
        if matches > best_matches:
            best_matches = matches
            best_offset = candidate_offset
            best_avg_error = np.mean(errors) if errors else None
            best_shift = shift
        elif matches == best_matches and errors and best_avg_error is not None:
            avg_error = np.mean(errors)
            if avg_error < best_avg_error:
                best_offset = candidate_offset
                best_avg_error = avg_error
                best_shift = shift
    if best_matches <= 0:
        return None
    return best_offset, best_matches, best_avg_error, best_shift

# For each session, compute the best offset.
computed_offsets = {}
for s in sorted(set(accel_df['Session']).union(set(mocap_df['Session']))):
    # Get sorted lists of times for this session.
    accel_s = accel_df[accel_df['Session'] == s].sort_values('Timestamp_dt')['Timestamp_dt'].tolist()
    mocap_s = mocap_df[mocap_df['Session'] == s].sort_values('Capture_dt')['Capture_dt'].tolist()
    result = best_offset_by_alignment(accel_s, mocap_s, tolerance=timedelta(seconds=5), max_shift=10)
    if result is None:
        print(f"Session {s}: No candidate offset produced any matches.")
        continue
    offset, count, avg_err, shift = result
    computed_offsets[s] = offset
    if avg_err is None:
        avg_err_str = "N/A"
    else:
        avg_err_str = f"{avg_err:.2f}"
    status = "Use Caution" if avg_err is not None and avg_err > 1 else "Good to Go"
    print(f"Session {s}: Best offset = {offset} (shift={shift}) | {count} matches | Avg error = {avg_err_str} sec ({status})")

#######################################
# 4. Apply the Computed Offsets
#######################################

def apply_offset_auto(row):
    s = row['Session']
    if s in computed_offsets:
        return row['Timestamp_dt'] + computed_offsets[s]
    else:
        return row['Timestamp_dt']

accel_df['Adjusted_time'] = accel_df.apply(apply_offset_auto, axis=1)

#######################################
# 5. Find Matching Mocap Files Using the Adjusted Times
#######################################

def find_matching_mocap(adjusted_time, mocap_entries, tolerance=timedelta(seconds=5)):
    matches = []
    for entry in mocap_entries:
        if abs(entry['Capture_dt'] - adjusted_time) <= tolerance:
            matches.append(entry)
    return matches

final_matches = []
for idx, row in accel_df.iterrows():
    s = row['Session']
    # Consider only mocap entries in the same session.
    mocap_entries = mocap_df[mocap_df['Session'] == s].to_dict(orient='records')
    matches = find_matching_mocap(row['Adjusted_time'], mocap_entries)
    if not matches:
        final_matches.append(None)
    elif len(matches) == 1:
        final_matches.append(matches[0])
    else:
        # If multiple candidates exist, choose the one with the smallest absolute time difference.
        best = min(matches, key=lambda m: abs(m['Capture_dt'] - row['Adjusted_time']))
        final_matches.append(best)

accel_df['Matched_Mocap'] = final_matches

#######################################
# 6. Duplicate Elimination: Auto-select the Longer Accelerometer Session
#######################################

# Create a mapping from each unique matched mocap file (by File and Capture_dt) to accel indices.
mocap_to_accel = {}
for idx, match in enumerate(final_matches):
    if match is not None:
        key = (match['File'], match['Capture_dt'])
        mocap_to_accel.setdefault(key, []).append(idx)

# For each mocap file matched to multiple accel files, keep the one with the longer session duration.
for key, indices in mocap_to_accel.items():
    if len(indices) > 1:
        best_idx = None
        best_duration = -1
        for i in indices:
            try:
                duration = float(accel_df.iloc[i].get("Session Duration (seconds)", 0))
            except:
                duration = 0
            if duration > best_duration:
                best_duration = duration
                best_idx = i
        for i in indices:
            if i != best_idx:
                final_matches[i] = None

accel_df['Matched_Mocap'] = final_matches

#######################################
# 7. Print Final Matched Files
#######################################

result_rows = []
for idx, row in accel_df.iterrows():
    match = row['Matched_Mocap']
    result_rows.append({
        "Accel Index": idx,
        "Accel Timestamp": row["Timestamp_dt"],
        "Adjusted Timestamp": row["Adjusted_time"],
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
