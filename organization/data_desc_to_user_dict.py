import pandas as pd
import json


def classify_mocap_type(mocap_id):
    if "Young" in mocap_id:
        return "Young"
    elif "Older" in mocap_id:
        return "Old"
    elif "PD" in mocap_id:
        return "Parkinsons"
    else:
        return "Unknown"


def generate_user_dictionary(user_to_mocap_path, local_data_description_path, output_json_path):
    # Load the CSV files
    user_to_mocap_df = pd.read_csv(user_to_mocap_path)
    local_data_description_df = pd.read_csv(local_data_description_path)

    # Ensure User ID format consistency
    user_to_mocap_df["User ID"] = user_to_mocap_df["User ID"].astype(str).str.zfill(4)
    local_data_description_df["User ID"] = local_data_description_df["User ID"].astype(str).str.zfill(4)

    # Merge the dataframes on User ID
    merged_df = local_data_description_df.merge(user_to_mocap_df, on="User ID", how="left")

    # Initialize the user list
    user_list = []

    # Iterate through the merged dataframe to construct the dictionary
    for _, row in merged_df.iterrows():
        user_id = row["User ID"]
        mocap_id = row["MoCapID"] if pd.notna(row["MoCapID"]) else "Unknown"
        user_type = classify_mocap_type(mocap_id)

        user_list.append({
            "user_id": user_id,
            "mocap_id": mocap_id,
            "type": user_type,
            "session_data": {
                "swiping": {
                    "walk": {
                        "session_1__trial_count": int(row.get("session_1 Walk and swipe Trials", 0)),
                        "session_2__trial_count": int(row.get("session_2 Walk and swipe Trials", 0))
                    },
                    "sit": {
                        "session_1__trial_count": int(row.get("session_1 Sit and swipe Trials", 0)),
                        "session_2__trial_count": int(row.get("session_2 Sit and swipe Trials", 0))
                    }
                },
                "typing": {
                    "walk": {
                        "session_1__trial_count": int(row.get("session_1 Walk and type Trials", 0)),
                        "session_2__trial_count": int(row.get("session_2 Walk and type Trials", 0))
                    },
                    "sit": {
                        "session_1__trial_count": int(row.get("session_1 Sit and type Trials", 0)),
                        "session_2__trial_count": int(row.get("session_2 Sit and type Trials", 0))
                    }
                }
            }
        })

    # Sort the list by User ID
    sorted_user_list = sorted(user_list, key=lambda x: x["user_id"])
    prepped_json = {
        "users": sorted_user_list
    }

    # Save to JSON file
    with open(output_json_path, "w") as json_file:
        json.dump(prepped_json, json_file, indent=4)

    print(f"User dictionary saved to {output_json_path}")

# Example usage:
generate_user_dictionary("../dataset_cleanup_operation/User_to_MoCap.csv", "local_data_description.csv", "output.json")
