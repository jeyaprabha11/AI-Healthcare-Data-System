import pandas as pd
import sys


# read data
def clean_healthcare_data(input_file):
    try:
        patient_data=pd.read_csv(input_file)
        print(f"data loaded successfully. {patient_data.shape}")
    except Exception as e:
        print(f"failed to load the data :{e}")
        sys.exit(1)

# standarize the column name
    patient_data.columns=patient_data.columns.str.strip().str.title().str.replace(" ","_")

# check and remove the spaces in text columns
    for column in patient_data.select_dtypes(include=["object","string"]).columns:
        patient_data[column]=patient_data[column].astype(str).str.strip()

    patient_data["Name"]=(patient_data["Name"].str.strip().str.title())

# check data types
    print(patient_data.dtypes)

# Date Conversion
    try:
        patient_data["Date_Of_Admission"]=pd.to_datetime(patient_data["Date_Of_Admission"],errors="coerce",dayfirst=True)
        patient_data["Discharge_Date"]=pd.to_datetime(patient_data["Discharge_Date"],errors="coerce",dayfirst=True)
  
    except Exception as e:
        print(f"Data Conversion failed: {e}")
        sys.exit(1)

# Add Length of stay column
    patient_data["Length_of_stay"]=(patient_data["Discharge_Date"]- patient_data["Date_Of_Admission"]).dt.days
    print("Length of stay calculated")

# check data types
    print(patient_data.dtypes)
#Remove Duplicates 
    before_duplicate=patient_data.shape[0]
    patient_data=patient_data.drop_duplicates()
    after_duplicate=patient_data.shape[0]
    removed_duplicate=before_duplicate - after_duplicate
    print(f"Removed Duplicate : {removed_duplicate}")

# Negative Value Handling 
    def handle_negative_values(patient_data):
    # handle negative billing amount
        if "Billing_Amount" in patient_data.columns:
            before=patient_data.shape[0]
            patient_data=patient_data[patient_data["Billing_Amount"]>=0]
            removed_billing=before-patient_data.shape[0]
            print(f"Negative Billing amount removed : {removed_billing} rows")

    # handle negative age
        if "Age" in patient_data.columns:
            before=patient_data.shape[0]
            patient_data=patient_data[(patient_data["Age"]>=0) & (patient_data["Age"]<=120)]
            removed_age=before-patient_data.shape[0]
            print(f"Negative Age removed : {removed_age} rows")
        
    # handle negative length of stay
        if "Length_of_stay" in patient_data.columns:
            before=patient_data.shape[0]
            patient_data=patient_data[patient_data["Length_of_stay"]>=0]
            removed_length_of_stay=before-patient_data.shape[0]
            print(f"Negative Lenght of stay removed : {removed_length_of_stay} rows")
    
        return patient_data

    patient_data=handle_negative_values(patient_data)

    print(f"Negative values and Dulicates Removed - total rows and columns {patient_data.shape}")

# check null 
    total_null=patient_data.isnull().sum().sum()
    if total_null== 0:
        print("no null values found")
    else :
        print(f"Null values detected. total null : {total_null}")


# check critical columns
    critical_cols=[
        "Name",
        "Date_Of_Admission",
        "Hospital",
        "Medical_Condition",
    ]
    for col in critical_cols:
        if patient_data[col].isnull().sum()>0:
            print(f" dropping nulls in {col}")
            patient_data=patient_data.dropna(subset=[col])
        

#check numeric columns
    numeric_cols=[
        "Age",
        "Billing_Amount",
        "Length_of_stay"
    ]
    for col in numeric_cols:
        if patient_data[col].isnull().sum()>0:
            median_value=patient_data[col].median()
            print(f"filling null values in {col} with median")
            patient_data[col]=patient_data[col].fillna(median_value)

# check categorical columns
    categorical_cols=[
        "Gender",
        "Blood_Type",
        "Insurance_Provider",
        "Medication",
        "Test_Results",
        "Admission_Type"
    ]
    for col in categorical_cols:
        if patient_data[col].isnull().sum()>0:
            print(f"filling null values in {col} with 'unknown' ")
            patient_data[col]=patient_data[col].fillna("Unknown")

    #check discharge date 
    if patient_data["Discharge_Date"].isnull().sum() > 0:
        print(f"filling missing discharge date with today's date")
        patient_data["Discharge_Date"]=patient_data["Discharge_Date"].fillna(pd.Timestamp.today())

# checking null after applying cleaning rule
    final_nulls=patient_data.isnull().sum().sum()
    if final_nulls == 0:
        print("No nulls- data cleaning completed successfully")
    else:
        print("nulls still present")
        sys.exit(1)


    return patient_data