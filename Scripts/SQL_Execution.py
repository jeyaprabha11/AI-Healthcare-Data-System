import pandas as pd
import mysql.connector 

def upload_to_mysql(csv_path):
    # 1. onnect to MySQL
    db=mysql.connector.connect(
        host="localhost",
        user="root",
        password="sqlserver@2025"
    )
    cursor=db.cursor()
    # 2. create database and table
    cursor.execute("CREATE DATABASE IF NOT EXISTS healthcare_db")
    cursor.execute("USE healthcare_db")

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS patient_data (
                  Patient_ID INT PRIMARY KEY,
            Name VARCHAR(255),
            Age INT,
            Gender VARCHAR(50),
            Blood_Type VARCHAR(10),
            Medical_Condition VARCHAR(255),
            Date_Of_Admission DATETIME ,
            Doctor VARCHAR(255),
            Hospital VARCHAR(255),
            Insurance_Provider VARCHAR(255),
            Billing_Amount DECIMAL(15, 2),
            Room_Number INT,
            Admission_Type VARCHAR(100),
            Discharge_Date DATETIME ,
            Medication VARCHAR(255),
            Test_Results VARCHAR(255),
            Length_of_stay INT
        )
                   """)
    
    # 3. read the cleaned csv 
    df=pd.read_csv(csv_path)

    for _,row in df.iterrows():
        sql = "INSERT INTO patient_data VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s) ON DUPLICATE KEY UPDATE Billing_Amount=VALUES(Billing_Amount)"
        cursor.execute(sql, tuple(row))

    db.commit()
    print("Data pushed to MySQL")
    db.close()

if __name__ == "__main__":
    path=r"D:\AI Healthcare Data System\Cleaneddata\healthcare_cleaned.csv"
    upload_to_mysql(path)




