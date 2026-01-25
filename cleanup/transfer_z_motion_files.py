import os
import json
import shutil
import re

folder_mappings = {
    'Session 1': 'session_1',
    'Session 1 new': 'session_1',
    'Session 2': 'session_2',
    'Session 2 new': 'session_2',
    'Session 2 New': 'session_2',
    'Sit and Swipe': 'sit_and_swipe',
    'Sit and Write': 'sit_and_type',
    'Walk and Swipe': 'walk_and_swipe',
    'Walk and Write': 'walk_and_type',
    'Walk and write': 'walk_and_type',
    'Sit and swipe': 'sit_and_swipe',
    'Sit and type': 'sit_and_type',
    'Walk and swipe': 'walk_and_swipe',
    'Walk and type': 'walk_and_type',
    'xtratrial': '',
    'xtratrials': ''
}
input_id = input("Input ID: ")
output_id = input("Output_ID: ")

output_path = f"./data/mocap_test_data/{output_id}"

datafile = input("Mocap username to read the data(young_09): ")

with open(f'./data/data_raw/mocap_data_{datafile}.json', 'r') as f:
    data = json.load(f)


for i, j, k in os.walk(f"./data/data_raw/{input_id}"):

    if i.split('/')[-2]=="z_Motion":
        c = {}
        trial_folder = ""
        session_name = ""
        p = 1
        
        for a in k:
            filename = a.split('.')[0]
            filename = filename.replace(" - Copy", "")
            if "do not use" in filename:
                print(f"\n file has do not use so will not be used. root{i} and file {filename}" )
                break                
            # elif " - Copy" in filename and "do not use" not in filename:
            #     filename.replace(" - Copy", "")
            # else:
            #     continue
            # print(filename)
            for b in data:
                if b['File'] == filename:
                    c[filename] = b["Capture Date"]
                # else:
                #     print(f"\n Filename not found in data file {filename}")
            session_name =  folder_mappings[i.split('/')[-3]]
            trial_folder = folder_mappings[i.split('/')[-1]]
            username = a[5:13].replace(" ", "-").lower()
            day_number = [f"day-{x}" for x in re.findall(r"Day (\d+)", a)]

            
            try:
                source_path = os.path.join(i, a)
                dest_file = os.path.join(output_path, session_name, trial_folder, c[filename], f"motion_capture_data__{username}_{day_number[0]}.csv")
                shutil.copy2(source_path, dest_file)
            except Exception as e:
                print ("\n",e)
                print("Source: ", source_path)
                print("Destination: ", dest_file)

            # else:
            #     print(source_path)
            #     print(dest_file)


            # trial_tmp = c[filename]
            

        # print(trial_folder,session_name,c, k)
        # print("--------------------")




