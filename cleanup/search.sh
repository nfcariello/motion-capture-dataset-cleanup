#!/bin/bash

# Check if User ID is provided
if [ -z "$1" ]; then
    echo "Usage: $0 <User ID>"
    exit 1
fi

user_id="$1"
base_dir="/home/$USER/Documents/2022_home_smartphone"  # Update with actual path
output_file="output_${user_id}.csv"

# Write CSV header if file does not exist
if [ ! -f "$output_file" ]; then
    echo "User ID,Directory Name,Path" > "$output_file"
fi

# Find matching directories by searching for user ID represented with a colon
find "$base_dir" -type d -regex ".*[:/]${user_id}$" | while read -r dir; do
    dir_name=$(basename "$dir")
    echo "$user_id,$dir_name,$dir" >> "$output_file"
done

echo "Results saved to $output_file"
