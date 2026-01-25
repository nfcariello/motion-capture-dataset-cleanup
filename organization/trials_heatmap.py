import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns


def generate_heatmap(csv_path):
    # Load the CSV file
    df = pd.read_csv(csv_path)

    # Select only 'type' trials and relevant columns
    type_trial_columns = [
        "session_1 Sit and type Trials", "session_2 Sit and type Trials",
        "session_1 Walk and type Trials", "session_2 Walk and type Trials"
    ]

    df_type_only = df[["User ID"] + type_trial_columns]

    # Filter out users who have zero trials across both sessions for any type
    df_type_only_filtered = df_type_only[(df_type_only.iloc[:, 1:] > 0).any(axis=1)]

    # Mark fully usable users
    df_type_only_filtered["Fully Usable"] = (
            (df_type_only_filtered["session_1 Sit and type Trials"] > 0) &
            (df_type_only_filtered["session_2 Sit and type Trials"] > 0) &
            (df_type_only_filtered["session_1 Walk and type Trials"] > 0) &
            (df_type_only_filtered["session_2 Walk and type Trials"] > 0)
    )

    # Filter only fully usable users
    df_fully_usable = df_type_only_filtered[df_type_only_filtered["Fully Usable"] == True]
    df_fully_usable = df_fully_usable.drop(columns=["Fully Usable"])

    # Sort users in ascending order
    df_fully_usable = df_fully_usable.sort_values(by="User ID")

    # Generate a heatmap
    plt.figure(figsize=(12, 10))  # Adjust size for readability
    ax = sns.heatmap(df_fully_usable.set_index("User ID"), cmap="RdYlGn", annot=True, fmt="d", cbar=True)

    # Ensure user IDs are readable
    ax.set_yticklabels(ax.get_yticklabels(), rotation=0, fontsize=10)

    plt.title("Heatmap of Trial Counts for Fully Usable Users (Green = Higher Counts)")
    plt.xlabel("Trial Type")
    plt.ylabel("User ID")
    plt.xticks(rotation=45, ha="right")
    plt.show()

# Example usage: generate_heatmap("data_description.csv")
