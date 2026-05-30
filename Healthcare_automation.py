import os
import glob
import sys
import shutil
import pandas as pd
from Scripts.Data_cleaning import clean_healthcare_data
from Scripts.SQL_Execution import upload_to_mysql

# path configuration
input_rawdata = r"D:\AI Healthcare Data System\Rawdata"
output_file = r"D:\AI Healthcare Data System\Cleaneddata\healthcare_cleaned.csv"
processed_folder = r"D:\AI Healthcare Data System\Processed"

print("Healthcare automation Script Started..")

files=glob.glob(os.path.join(input_rawdata,"*.csv"))
if not files:
    print("no files found")
    sys.exit(0)
input_file=max(files,key=os.path.getctime)
print(f"files selected : {input_file}")

# Call the cleaning function from Scripts.Data_cleaning
patient_data = clean_healthcare_data(input_file)

if patient_data is not None:
    # Append data
    try:
        if os.path.exists(output_file):
            existing=pd.read_csv(output_file)
            if "Patient_ID" not in existing.columns:
                existing["Patient_ID"]=range(1,len(existing)+1)
            # get max patient_id
            max_id=existing["Patient_ID"].max()
            #create new id for newly added data
            patient_data=patient_data.copy()
            patient_data["Patient_ID"]= range(max_id+1,max_id+1+len(patient_data))
            final_data=pd.concat([existing,patient_data],ignore_index=True)
            print("Append with existing data")
        else:
            patient_data=patient_data.copy()
            patient_data["Patient_ID"]=range(1,len(patient_data)+1)
            final_data=patient_data
            print("created new file with cleaned data")
    except Exception as e:
        print(f"Append failed {e}")
        sys.exit(1)
        
# DeDuplication
    try:
        before_final=final_data.shape[0]
        final_data=final_data.drop_duplicates(subset=["Name","Date_Of_Admission","Hospital"],keep="last")
        removed_depulication=before_final - final_data.shape[0]
        print(f"Deduplication Removed : {removed_depulication}")
    except Exception as e:
        print(f"Deduplication failed {e} ")
        sys.exit(1)

# Save the file
    try:
        cols=['Patient_ID']+[C for  C in final_data.columns if C != 'Patient_ID']
        final_data = final_data[cols]
        final_data.to_csv(output_file, index=False)
        print(f"Cleaned data saved. Total rows and columns : {final_data.shape}")
        # upload to MySQL
        upload_to_mysql(output_file)
    except Exception as e:
        print(f"Failed to save cleaned file {e} ")
        sys.exit(1)

# Move processed raw file 
    try:
    
        os.makedirs(processed_folder, exist_ok=True)

        dest_path = os.path.join(
            processed_folder,
            os.path.basename(input_file)
        )

        shutil.move(input_file, dest_path)
        print(f"Raw file moved to processed folder: {dest_path}")

    except Exception as e:
        print(f"File move failed: {e}")
        sys.exit(1)


print("Heathcare Automation scripts executed successfully ")