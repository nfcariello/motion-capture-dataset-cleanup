# Dataset Preparation Documentation

This repository documents the data preparation, cleanup, and organization processes used for the smartphone-motion capture biometric authentication research dataset.
Details about the collection, organization, and nuances of this dataset, along with the dataset itself (publicly available), can be found at: [NYIT Smartphone Activity Dataset](https://www.nyit-lamp.com/dataset/dataset4/).

**Note:** This repository serves as documentation of the dataset preparation methodology. It is separate from the main authentication pipeline and is provided for transparency and reproducibility purposes.

## Overview

The raw dataset collected from research participants required significant preprocessing before it could be used in the authentication pipeline. This repository contains the scripts and documentation for:

1. **Data Cleanup** - Aligning phone sensor data with motion capture recordings
2. **Data Organization** - Structuring the dataset into a consistent format for analysis

## Repository Structure

```
dataset_preparation_repository/
├── README.md                    # This file
├── cleanup/                     # Data cleanup scripts
│   ├── run_user_cleanup.py      # Main cleanup orchestration script
│   ├── copy_raw_files_to_clean.py
│   ├── get_accel_timestamps.py
│   ├── motion_capture_file_alignment.py
│   ├── motion_file_alignment_auto.py
│   ├── acceleration_alignment.py
│   ├── search_server_files.py
│   ├── missing_file_search.py
│   ├── transfer_z_motion_files.py
│   ├── file_size.py
│   ├── get_avail_motion_capture_file_timestamps.py
│   └── *.csv                    # Supporting data files
│
├── organization/                # Dataset organization scripts
│   ├── dataset_description.py   # Validates and describes dataset structure
│   ├── dataset_reorganization_validation.py
│   ├── data_desc_to_user_dict.py
│   ├── viable_typing_users.py
│   ├── heatmap.py               # Visualization of data availability
│   ├── trials_heatmap.py
│   ├── check_local_sizes.py
│   ├── check_file_size_vs_local.py
│   ├── *.txt                    # User ID lists by category
│   └── *.csv                    # Dataset summaries
│
├── analysis/                    # Dataset analysis scripts
│   ├── dataset_analysis.py      # Core dataset analysis
│   ├── dataset_keystroke_viability.py  # Keystroke data viability checks
│   ├── keystroke_count.py       # Keystroke counting utilities
│   ├── motion_data_alignment3.py # Motion capture alignment
│   └── *.csv                    # Analysis results and mappings
│
└── docs/                        # Additional documentation
```

## Data Cleanup Process

The cleanup process involves several key steps:

### 1. File Extraction and Copying
- `copy_raw_files_to_clean.py`: Copies raw phone sensor files from the collection directory to a clean working directory

### 2. Timestamp Extraction
- `get_accel_timestamps.py`: Extracts timestamps from accelerometer files to establish timing baselines

### 3. Motion Capture Alignment
- `motion_capture_file_alignment.py`: Matches motion capture recordings to corresponding phone sensor sessions based on timestamps
- `motion_file_alignment_auto.py`: Automated version for batch processing
- `acceleration_alignment.py`: Aligns accelerometer data with motion capture timing

### 4. File Discovery and Transfer
- `search_server_files.py`: Searches for additional files on the data server
- `missing_file_search.py`: Identifies missing files that need to be located
- `transfer_z_motion_files.py`: Transfers motion capture files from remote storage

### 5. Orchestration
- `run_user_cleanup.py`: Main script that orchestrates the entire cleanup pipeline for a single user
- `run_user_cleanup__home_users.py`: Variant for home-collected data

## Data Organization

### Dataset Structure Validation
- `dataset_description.py`: Validates that the dataset follows the expected structure and generates summary statistics
- `dataset_reorganization_validation.py`: Validates reorganized datasets

### Expected Directory Structure
```
dataset/
└── {user_id}/
    ├── session_1/
    │   ├── sit_and_swipe/
    │   │   └── {trial_folders}/
    │   ├── sit_and_type/
    │   ├── walk_and_swipe/
    │   └── walk_and_type/
    └── session_2/
        └── {same structure as session_1}
```

### User Classification
The organization scripts categorize users into different groups (stored in `.txt` files):
- **Enrollment IDs**: Users with data suitable for enrollment
- **Imposter IDs**: Users designated for impostor testing (by session)
- **Not Eligible IDs**: Users excluded from analysis

### Visualization
- `heatmap.py` / `trials_heatmap.py`: Generate visual representations of data availability across users and conditions

## Dataset Analysis

The `analysis/` directory contains scripts for analyzing the prepared dataset:

- **`dataset_analysis.py`**: Core analysis of dataset characteristics
- **`dataset_keystroke_viability.py`**: Determines which users have sufficient keystroke data for analysis
- **`keystroke_count.py`**: Counts and summarizes keystroke samples per user
- **`motion_data_alignment3.py`**: Aligns motion capture data with phone sensor timestamps

### Output Files
The analysis scripts generate various CSV files documenting:
- Motion capture file matches and alignments
- Valid folder summaries
- User-to-motion-capture mappings by demographic group (Young, Older, PD)

## Usage Notes

These scripts were designed for the specific dataset used in this research. To adapt them for other datasets:

1. Update path variables to point to your data locations
2. Modify the expected directory structure constants as needed
3. Adjust the timestamp parsing logic for your file naming conventions
4. Update user-to-motion-capture mapping files

## Dependencies

```
pandas
numpy
python-dotenv
matplotlib (for visualizations)
```

## Related Repository

The main authentication pipeline that uses the prepared dataset is available at:
- [behavioral-biometrics-pipeline](https://github.com/nfcariello/behavioral-biometrics-pipeline)

## License

MIT License - See LICENSE file for details.

## Citation

If you use these scripts or methodology in your research, please cite the resulting updated dataset or my dissertation work:

```
@misc{NYIT_dataset:2025,
  author = {Cariello, Nicholas and Gallagher, Rosemary and Balagani, Kiran and Kurtzer, Issac and Gasti, Paolo},
  title = {{New York Institute of Technology Smartphone Activity Dataset}},
  year = {2025},
  url = {https://www.nyit-lamp.com/dataset/dataset4/},
}

@phdthesis{cariello2026biometricthesis,
  title={Biometric Authentication Using Smartphone Interaction and Motion Capture Data},
  author={Nicholas Cariello},
  year={2026},
  school={New York Institute of Technology}
}
```
