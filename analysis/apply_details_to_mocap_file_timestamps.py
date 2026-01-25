import pandas as pd
import re


# Define extraction functions
def extract_mocap_user_young(directory):
    match = re.search(r'Young \d{2}', directory)
    return match.group(0) if match else None


def extract_mocap_user_older(directory):
    match = re.search(r'Older \d{2}', directory)
    return match.group(0) if match else None


def extract_mocap_user_pd(directory):
    match = re.search(r'PD \d{2}', directory)
    return match.group(0) if match else None


def extract_session(text):
    if re.search(r'\b(Day 1\d{2})\b', text, re.IGNORECASE):
        return "1"
    elif re.search(r'\b(Day 2\d{2})\b', text, re.IGNORECASE):
        return "2"
    elif re.search(r'\b(1|one|Session 1|Day 1)\b', text, re.IGNORECASE):
        return "1"
    elif re.search(r'\b(2|two|Session 2|Day 2)\b', text, re.IGNORECASE):
        return "2"
    else:
        return None


# Load datasets
young_file = "./data/data_raw/young_motion_capture_timestamps.csv"
older_file = "./data/data_raw/older_motion_capture_timestamps.csv"
pd_file = "./data/data_raw/parkinsons_motion_capture_timestamps.csv"

df_young = pd.read_csv(young_file)
df_older = pd.read_csv(older_file)
df_pd = pd.read_csv(pd_file)

# Process Young dataset
df_young['MoCap_User'] = df_young['Directory'].apply(extract_mocap_user_young)
df_young['session'] = df_young['Directory'].apply(extract_session).combine_first(
    df_young['File'].apply(extract_session))

# Process Older dataset
df_older['MoCap_User'] = df_older['Directory'].apply(extract_mocap_user_older)
df_older['session'] = df_older['Directory'].apply(extract_session).combine_first(
    df_older['File'].apply(extract_session))

# Process PD dataset
df_pd['MoCap_User'] = df_pd['Directory'].apply(extract_mocap_user_pd)
df_pd['session'] = df_pd['Directory'].apply(extract_session).combine_first(df_pd['File'].apply(extract_session))

# Save the updated datasets
df_young.to_csv("./data/data_raw/updated_young_motion_capture.csv", index=False)
df_older.to_csv("./data/data_raw/updated_older_motion_capture.csv", index=False)
df_pd.to_csv("./data/data_raw/updated_parkinsons_motion_capture.csv", index=False)

print("Processing complete. Updated files saved:")
print("- updated_young_motion_capture.csv")
print("- updated_older_motion_capture.csv")
print("- updated_parkinsons_motion_capture.csv")
