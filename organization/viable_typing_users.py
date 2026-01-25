import pandas as pd

# Load the CSV file
file_path = "local_data_description.csv"  # Update with your actual file path
df = pd.read_csv(file_path)

# Define function to determine eligibility per condition
def categorize_users(df, sit_col_s1, sit_col_s2, walk_col_s1, walk_col_s2):
    # Users viable for enrollment in sitting condition
    enrollment_sit = df[
        (df[sit_col_s1] > 0) & (df[sit_col_s2] > 0)
    ]['User ID'].tolist()

    # Users viable for enrollment in walking condition
    enrollment_walk = df[
        (df[walk_col_s1] > 0) & (df[walk_col_s2] > 0)
    ]['User ID'].tolist()

    # Users eligible as imposters for sitting condition
    imposter_sit_s1 = df[
        (df[sit_col_s1] > 0) & (df[sit_col_s2] == 0)
    ]['User ID'].tolist()

    imposter_sit_s2 = df[
        (df[sit_col_s1] == 0) & (df[sit_col_s2] > 0)
    ]['User ID'].tolist()

    # Users eligible as imposters for walking condition
    imposter_walk_s1 = df[
        (df[walk_col_s1] > 0) & (df[walk_col_s2] == 0)
    ]['User ID'].tolist()

    imposter_walk_s2 = df[
        (df[walk_col_s1] == 0) & (df[walk_col_s2] > 0)
    ]['User ID'].tolist()

    # Users not eligible for sitting
    not_eligible_sit = df[
        (df[sit_col_s1] == 0) & (df[sit_col_s2] == 0)
    ]['User ID'].tolist()

    # Users not eligible for walking
    not_eligible_walk = df[
        (df[walk_col_s1] == 0) & (df[walk_col_s2] == 0)
    ]['User ID'].tolist()

    return {
        "Enrollment (Sit)": len(enrollment_sit),
        "Enrollment (Walk)": len(enrollment_walk),
        "Imposter (Sit, Session 1)": len(imposter_sit_s1),
        "Imposter (Sit, Session 2)": len(imposter_sit_s2),
        "Imposter (Walk, Session 1)": len(imposter_walk_s1),
        "Imposter (Walk, Session 2)": len(imposter_walk_s2),
        "Not Eligible (Sit)": len(not_eligible_sit),
        "Not Eligible (Walk)": len(not_eligible_walk),
        "Enrollment Sit IDs": enrollment_sit,
        "Enrollment Walk IDs": enrollment_walk,
        "Imposter Sit S1 IDs": imposter_sit_s1,
        "Imposter Sit S2 IDs": imposter_sit_s2,
        "Imposter Walk S1 IDs": imposter_walk_s1,
        "Imposter Walk S2 IDs": imposter_walk_s2,
        "Not Eligible Sit IDs": not_eligible_sit,
        "Not Eligible Walk IDs": not_eligible_walk,
    }

# Perform the assessment
stats_results = categorize_users(df,
                                 'session_1 Sit and type Trials', 'session_2 Sit and type Trials',
                                 'session_1 Walk and type Trials', 'session_2 Walk and type Trials')

# Display statistics summary
stats_summary = {key: value for key, value in stats_results.items() if isinstance(value, int)}

print("Statistics Summary:")
for category, count in stats_summary.items():
    print(f"{category}: {count}")

# Save user ID lists to text files
for category, user_list in stats_results.items():
    if isinstance(user_list, list):
        with open(f"{category.replace(' ', '_')}.txt", "w") as f:
            f.write("\n".join(user_list))

print("User ID lists saved to text files.")
