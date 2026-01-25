import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

# Load the CSV file
file_path = "local_data_description.csv"  # Change this to your actual file path
df = pd.read_csv(file_path)

# Extract relevant columns for keystroke trials
keystroke_columns = [
    'session_1 Sit and type Trials', 'session_1 Walk and type Trials',
    'session_2 Sit and type Trials', 'session_2 Walk and type Trials'
]

# Select only the relevant columns along with User ID
keystroke_data = df[['User ID'] + keystroke_columns]

# Rename columns for clarity
keystroke_data.rename(columns={
    'session_1 Sit and type Trials': 'Session 1 - Sit and Type',
    'session_1 Walk and type Trials': 'Session 1 - Walk and Type',
    'session_2 Sit and type Trials': 'Session 2 - Sit and Type',
    'session_2 Walk and type Trials': 'Session 2 - Walk and Type'
}, inplace=True)

# Set User ID as index and sort in ascending order
keystroke_data.set_index('User ID', inplace=True)
keystroke_data = keystroke_data.sort_index(ascending=True)

# Create heatmap with increased height
plt.figure(figsize=(12, 10))  # Adjusted size for better readability

# Create heatmap with rotated x-axis labels
sns.heatmap(keystroke_data, annot=True, cmap="RdYlGn", fmt="d", linewidths=0.5, linecolor="black")

# Labels and title
plt.xticks(rotation=45)  # Rotate x-axis labels diagonally
plt.xlabel("Session and Trial Type")
plt.ylabel("User ID")
plt.title("Heatmap of Keystroke Trials (Sit and Type vs. Walk and Type)")

# Show plot
plt.show()
