import math
import os
import re
import csv
import numpy as np
from Code import functions
from sklearn.preprocessing import MinMaxScaler
import numpy as np
import matplotlib.pyplot as plt



def phone_accelerometer_extraction(path):
    t = []
    x = []
    y = []
    z = []
    with open(path) as file:
        files = csv.reader(file)
        next(files)
        for row in files:
            if len(row) > 2 and row[0] != 'Epoch Time' and row[0] != ' Epoch Time' and row[0] != ' ':
                t.append(float(row[0]))
                x.append(float(row[1]))
                y.append(float(row[2]))
                z.append(float(row[3]))

    phone_accel = list(zip(x, y, z))
    return phone_accel


def phone_from_motion_extraction(path):
    phone_motion = []
    with open(path) as file:
        files = csv.reader(file)
        operator = 0
        debug = 0
        missing = 0
        for row in files:
            missingrow = 0
            if any('LFHD' in s for s in row):
                operator = 1
                next(files)
                next(files)
            if operator == 1 and len(row) > 0 and (row[0] != ''):
                try:
                    phone_motion.append(
                        (float(row[125]), float(row[126]), float(row[127])))
                except:
                    missingrow = 1
                    phone_motion.append((np.nan, np.nan, np.nan))

    return phone_motion


def phone_swipe_accel_magnitude(data):
    mag = []
    for i in range(len(data)):
        mag.append(abs(math.sqrt(data[i][0] ** 2 + data[i][1] ** 2 + data[i][2] ** 2) - 1))

    return mag


def convert_mm_to_m(x1_mm, y1_mm, z1_mm, x2_mm, y2_mm, z2_mm):
    conversion_factor = 1000  # 1000 millimeters in a meter

    x1_m = x1_mm / conversion_factor
    y1_m = y1_mm / conversion_factor
    z1_m = z1_mm / conversion_factor

    x2_m = x2_mm / conversion_factor
    y2_m = y2_mm / conversion_factor
    z2_m = z2_mm / conversion_factor

    return x1_m, y1_m, z1_m, x2_m, y2_m, z2_m


def calculate_distance(x1, y1, z1, x2, y2, z2):
    # convert to meter unit
    x1_m, y1_m, z1_m, x2_m, y2_m, z2_m = convert_mm_to_m(x1, y1, z1, x2, y2, z2)
    return math.sqrt((x2_m - x1_m) ** 2 + (y2_m - y1_m) ** 2 + (z2_m - z1_m) ** 2)


def calculate_velocity(distance, time_interval):
    return distance / time_interval


def calculate_acceleration(velocity1, velocity2, time_interval):
    return abs(velocity2 - velocity1) / time_interval


def compute_acceleration(data, time_interval):
    velocities = []
    accelerations = []

    # Calculate velocities
    for i in range(1, len(data)):
        distance = calculate_distance(data[i - 1][0], data[i - 1][1], data[i - 1][2], data[i][0], data[i][1],
                                      data[i][2])
        velocity = calculate_velocity(distance, time_interval)
        velocities.append(velocity)

    # Calculate accelerations
    for i in range(1, len(velocities)):
        acceleration = calculate_acceleration(velocities[i - 1], velocities[i], time_interval)
        accelerations.append(acceleration)

    return accelerations


def normalization(arr):
    normalized_arr = []
    min_val = np.min(arr)
    max_val = np.max(arr)
    for value in arr:
        normalized_arr.append((value - min_val) / (max_val - min_val))
    return normalized_arr


def calculate_absolute_distances(phone, motion):
    phone_length = len(phone)
    motion_length = len(motion)

    results = []

    if phone_length > motion_length:
        # Shift motion array and calculate absolute distances
        for shift in range(phone_length - motion_length + 1):
            shifted_phone = phone[shift:shift + motion_length]
            absolute_distances = np.abs(np.array(shifted_phone) - np.array(motion))
            sum_absolute_distances = np.sum(absolute_distances)
            results.append(sum_absolute_distances)
    else:
        # Shift phone array and calculate absolute distances
        for shift in range(motion_length - phone_length + 1):
            shifted_motion = motion[shift:shift + phone_length]
            absolute_distances = np.abs(np.array(phone) - np.array(shifted_motion))
            sum_absolute_distances = np.sum(absolute_distances)
            results.append(sum_absolute_distances)

    # return the lowest value of the results

    # Example array of np.float64 values
    y_values = results

    # Create x-axis values as 1, 2, 3, ... corresponding to each y value
    x_values = np.arange(1, len(y_values) + 1)

    # # Plot the data
    # plt.figure(figsize=(50, 10))
    # plt.plot(x_values, y_values, linestyle='-')
    # plt.xlabel('Index')
    # plt.ylabel('Y Value')
    # plt.title('Plot of np.float64 Values')
    # plt.xticks(x_values)  # Ensure ticks are at 1, 2, 3, etc.
    # # plt.grid(True)
    # plt.show()

    result = min(results)

    return result


def sliding_distance(A, B, metric='L2', min_overlap=100):
    """
    Slide array B relative to array A and compute a distance metric on the overlapping regions.

    Parameters:
    - A, B: array-like sensor data.
    - metric: 'L2' (Euclidean) or 'L1' (absolute) distance.
    - min_overlap: Minimum number of overlapping points required.

    Returns:
    - shifts: Array of shift values.
    - distances: Array of computed distances for each shift.
    """
    # Ensure A and B are numpy arrays.
    A = np.asarray(A)
    B = np.asarray(B)

    # Determine the range of shifts.
    # When sliding B relative to A, a shift 'k' means that B[0] aligns with A[k] (if k >= 0)
    # or B[-k] aligns with A[0] (if k < 0).
    # To ensure at least min_overlap samples, we define:
    #   k_min = -len(B) + min_overlap   and   k_max = len(A) - min_overlap
    shifts = np.arange(-len(B) + min_overlap, len(A) - min_overlap + 1)
    distances = []

    for k in shifts:
        # Compute the overlapping indices for A and B.
        # For A:
        start_A = max(0, k)
        end_A = min(len(A), k + len(B))
        # For B:
        start_B = max(0, -k)
        end_B = min(len(B), len(A) - k)

        A_overlap = A[start_A:end_A]
        B_overlap = B[start_B:end_B]

        # Check if overlap is sufficient and the lengths match.
        if len(A_overlap) < min_overlap or len(B_overlap) < min_overlap or len(A_overlap) != len(B_overlap):
            distances.append(np.nan)
        # else:
        #     if metric == 'L2':
        #         # Compute Euclidean (L2) distance.
        #         dist = np.sqrt(np.sum((A_overlap - B_overlap) ** 2))
        #     elif metric == 'L1':
        #         # Compute Manhattan (L1) distance.
        #         dist = np.sum(np.abs(A_overlap - B_overlap))
        #     else:
        #         raise ValueError("Unsupported metric. Use 'L1' or 'L2'.")
        #     distances.append(dist)
        else:
            if metric == 'L2':
                # Compute the root-mean-squared difference.
                diff = A_overlap - B_overlap
                dist = np.sqrt(np.mean(diff ** 2))
            elif metric == 'L1':
                # Compute the mean absolute difference.
                dist = np.mean(np.abs(A_overlap - B_overlap))
            else:
                raise ValueError("Unsupported metric. Use 'L1' or 'L2'.")
            distances.append(dist)

    return shifts, np.array(distances)



def get_acceleration_alignment(accel_file_path, mocap_file_path):
    phone_accel = phone_accelerometer_extraction(accel_file_path)
    mocap_file_path = mocap_file_path.replace("/home/$USER/", "/path/to/your/Library/Application Support/Mountain Duck/Volumes.noindex/public.rack3.bignet.work – SFTP.localized/")

    phone_motion = phone_from_motion_extraction(mocap_file_path)

    phone_swipe_accel = phone_swipe_accel_magnitude(phone_accel)
    normalized_phone_swipe_accel = normalization(phone_swipe_accel)

    phone_motion_accel = compute_acceleration(phone_motion, 0.01)
    normalized_phone_motion_accel = normalization(phone_motion_accel)

    # Plot the normalized acceleration data and the normalized motion data
    plt.figure(figsize=(40, 10))
    plt.plot(normalized_phone_swipe_accel, label='Phone Swipe Acceleration')
    plt.plot(normalized_phone_motion_accel, label='Phone Motion Acceleration')
    plt.xlabel('Index')
    plt.ylabel('Acceleration')
    plt.title('Normalized Acceleration Data')
    plt.legend()
    plt.grid(True)
    plt.show()

    results = calculate_absolute_distances(normalized_phone_swipe_accel, normalized_phone_motion_accel)
    return results
    # Compute distances with a minimum overlap threshold
    # shifts, distances = sliding_distance(normalized_phone_swipe_accel, normalized_phone_motion_accel, metric='L2', min_overlap=100)
    #
    # # Plot the distance metric versus shift
    # plt.figure(figsize=(8, 4))
    # plt.plot(shifts, distances)
    # plt.xlabel('Shift (lag) in ms increments')
    # plt.ylabel('Distance')
    # plt.title('Sliding Distance Metric Between A and B')
    # plt.grid(True)
    # plt.show()


    return min(distances)