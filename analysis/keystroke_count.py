import os
import pandas as pd

# Define the root directory where all user folders are located
root_dir = "./data/mocap_out"  # Replace this with your actual path

# Define sit and walk folder identifiers
sit_keywords = ['sit_and_write', 'sit_and_type']
walk_keywords = ['walk_and_write', 'walk_and_type']

# Prepare to store summary statistics per user
user_summaries = {}

# Traverse user directories
for user in os.listdir(root_dir):
    user_path = os.path.join(root_dir, user)
    if not os.path.isdir(user_path):
        continue

    sit_keystrokes = 0
    sit_trials = 0
    walk_keystrokes = 0
    walk_trials = 0

    for session in os.listdir(user_path):
        session_path = os.path.join(user_path, session)
        if not os.path.isdir(session_path):
            continue

        for activity in os.listdir(session_path):
            activity_path = os.path.join(session_path, activity)
            if not os.path.isdir(activity_path):
                continue

            activity_lower = activity.lower()
            is_sit = any(keyword in activity_lower for keyword in sit_keywords)
            is_walk = any(keyword in activity_lower for keyword in walk_keywords)

            if not (is_sit or is_walk):
                continue

            for trial in os.listdir(activity_path):
                trial_path = os.path.join(activity_path, trial)
                if not os.path.isdir(trial_path):
                    continue

                keystroke_file = os.path.join(trial_path, "keystrokes_data.csv")
                if os.path.exists(keystroke_file):
                    try:
                        df = pd.read_csv(keystroke_file, header=None, names=["timestamp", "key"], on_bad_lines='skip')
                        df = df.dropna()
                        num_keystrokes = len(df)
                        if is_sit:
                            sit_keystrokes += num_keystrokes
                            sit_trials += 1
                        elif is_walk:
                            walk_keystrokes += num_keystrokes
                            walk_trials += 1
                    except Exception as e:
                        print(f"Error reading {keystroke_file}: {e}")

    total_keystrokes = sit_keystrokes + walk_keystrokes
    total_trials = sit_trials + walk_trials

    user_summaries[user] = {
        "avg_sit": sit_keystrokes / sit_trials if sit_trials > 0 else 0,
        "avg_walk": walk_keystrokes / walk_trials if walk_trials > 0 else 0,
        "avg_overall": total_keystrokes / total_trials if total_trials > 0 else 0,
        "total_sit": sit_keystrokes,
        "total_walk": walk_keystrokes,
        "total_trials": total_trials,
        "total_keystrokes": total_keystrokes
    }

import pprint
pprint.pprint(user_summaries)
