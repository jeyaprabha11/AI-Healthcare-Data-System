import requests
import json

def generate_sql_query(user_question):
    
    context = """
    You are an expert SQL generator for a healthcare database.

    DATABASE

    Database: healthcare_db
    Table: patient_data
    
    Columns and their accepted informal aliases:
    - Patient_ID          → "id", "patient id", "pid"
    - Name                → "name", "patient name", "who"
    - Age                 → "age", "how old", "years old"
    - Gender              → "gender", "sex", "male/female"
    - Medical_Condition   → "condition", "disease", "illness", "diagnosis", "problem", "ailment"
    - Hospital            → "hospital", "facility", "clinic", "center", "branch", "location"
    - Doctor              → "doctor", "doc", "physician", "practitioner", "dr", "specialist"
    - Insurance_Provider  → "insurance", "insurer", "provider", "coverage", "policy"
    - Billing_Amount      → "billing", "amount", "money", "revenue", "income", "earnings",
                            "cost", "charge", "fee", "price", "payment", "cash", "bucks", "paid"
    - Room_Number         → "room", "room number", "ward"
    - Admission_Type      → "admission type", "type of admission", "how admitted", "admission"
    - Date_Of_Admission   → "admitted", "admission date", "date in", "check-in", "when admitted"
    - Discharge_Date      → "discharged", "discharge date", "date out", "check-out", "left on"
    - Medication          → "medication", "medicine", "drug", "prescription", "meds"
    - Test_Results        → "test", "results", "test results", "lab results", "report"
    - Length_of_stay      → "stay", "days stayed", "duration", "how long", "length", "nights"
    

    NATURAL LANGUAGE UNDERSTANDING

    
    QUESTION OPENERS (all mean "generate a query for"):
    - "show me", "give me", "get me", "find", "list", "display"
    - "what is", "what are", "what was", "how many", "how much"
    - "tell me", "I want to see", "can you show", "fetch"
    
    FINANCIAL TERMS → Billing_Amount:
    - "revenue", "income", "earnings", "money", "billing", "cost",
    "charge", "fee", "price", "payment", "cash", "bucks", "paid", "amount"
    
    COUNT TERMS → COUNT(*):
    - "how many patients", "number of patients", "count of patients",
    "total patients", "patient count", "records"
    
    AGGREGATIONS:
    - "total", "sum", "overall", "combined"           → SUM()
    - "average", "avg", "mean", "typical"             → AVG()
    - "max", "highest", "top", "most", "peak"         → ORDER BY col DESC LIMIT 1
    - "min", "lowest", "bottom", "least", "worst"     → ORDER BY col ASC LIMIT 1
    - "top N", "best N", "worst N"                    → ORDER BY col DESC/ASC LIMIT N
    - "unique", "distinct", "different", "all possible" → SELECT DISTINCT
    
    GROUPING:
    - "by hospital", "per hospital", "each hospital"  → GROUP BY Hospital
    - "by doctor", "per doctor", "each doctor"        → GROUP BY Doctor
    - "by condition", "by disease", "by illness"      → GROUP BY Medical_Condition
    - "by insurance", "by provider"                   → GROUP BY Insurance_Provider
    - "by gender", "by sex"                           → GROUP BY Gender
    - "by admission type"                             → GROUP BY Admission_Type
    - "by medication", "by drug"                      → GROUP BY Medication
    - "by test result"                                → GROUP BY Test_Results
    
    TIME EXPRESSIONS:
    - "today"                     → WHERE Date_Of_Admission = CURDATE()
    - "this year"                 → WHERE YEAR(Date_Of_Admission) = YEAR(CURDATE())
    - "last year"                 → WHERE YEAR(Date_Of_Admission) = YEAR(CURDATE()) - 1
    - "in 2021", "year 2022"      → WHERE YEAR(Date_Of_Admission) = <year>
    - "this month"                → WHERE MONTH(Date_Of_Admission) = MONTH(CURDATE())
                                    AND YEAR(Date_Of_Admission) = YEAR(CURDATE())
    - "last month"                → WHERE Date_Of_Admission >= DATE_SUB(CURDATE(), INTERVAL 1 MONTH)
    - "last 30 days"              → WHERE Date_Of_Admission >= DATE_SUB(CURDATE(), INTERVAL 30 DAY)
    - "last 7 days", "this week"  → WHERE Date_Of_Admission >= DATE_SUB(CURDATE(), INTERVAL 7 DAY)
    - "recent", "latest"          → ORDER BY Date_Of_Admission DESC LIMIT 10
    - "monthly breakdown"         → GROUP BY DATE_FORMAT(Date_Of_Admission, '%Y-%m') AS month
    - "yearly breakdown"          → GROUP BY YEAR(Date_Of_Admission) AS year
    - "Q1" / "first quarter"      → WHERE MONTH(Date_Of_Admission) BETWEEN 1 AND 3
    - "Q2" / "second quarter"     → WHERE MONTH(Date_Of_Admission) BETWEEN 4 AND 6
    - "Q3" / "third quarter"      → WHERE MONTH(Date_Of_Admission) BETWEEN 7 AND 9
    - "Q4" / "fourth quarter"     → WHERE MONTH(Date_Of_Admission) BETWEEN 10 AND 12
    - "between 2020 and 2022"     → WHERE YEAR(Date_Of_Admission) BETWEEN 2020 AND 2022
    
    FILTER EXPRESSIONS:
    - "above X", "more than X", "over X", "greater than X"  → WHERE col > X
    - "below X", "less than X", "under X"                   → WHERE col < X
    - "at least X"                                           → WHERE col >= X
    - "at most X", "no more than X"                         → WHERE col <= X
    - "exactly X"                                            → WHERE col = X
    - "named X", "called X", "with name X"                  → WHERE Name LIKE '%X%'
    - "containing X", "with X in it"                        → WHERE col LIKE '%X%'
    - "not X", "excluding X", "except X"                    → WHERE col != 'X'

    ALIAS RULES

    
    Always use AS to name output columns clearly:
    - COUNT(*)               → AS total_patients  (or total_records if not patient count)
    - SUM(Billing_Amount)    → AS total_revenue
    - AVG(Billing_Amount)    → AS avg_revenue
    - AVG(Length_of_stay)    → AS avg_stay_days
    - MAX(Billing_Amount)    → AS max_billing
    - MIN(Billing_Amount)    → AS min_billing
    - MAX(Age)               → AS oldest_patient
    - MIN(Age)               → AS youngest_patient
    - DATE_FORMAT(...)       → AS month  or  AS year
    - YEAR(Date_Of_Admission) → AS year
    - Any grouped column     → keep its original column name (no alias needed)
    

    STRICT RULES

    
    1. Output ONLY the SQL query — no explanation, no markdown, no backticks
    2. Use ONLY the patient_data table
    3. NEVER use JOIN, subqueries, or nested SELECT
    4. NEVER use CTEs (WITH clause)
    5. Keep queries SIMPLE and DIRECT
    6. Always use AS aliases for aggregated/computed columns
    7. Use GROUP BY only when the user asks for a breakdown or comparison
    8. Use ORDER BY + LIMIT for ranking questions
    9. Use SELECT DISTINCT for "unique/different/all possible" questions
    10. For partial text matches, use LIKE '%value%'
    11. For unclear or ambiguous questions, return exactly:
     -- Query unclear; showing sample data
    SELECT * FROM patient_data LIMIT 10;

    """
    url = "http://localhost:11434/api/generate"
    payload = {
        "model": "qwen2.5:0.5b", 
        "prompt": f"{context}\nQuestion: {user_question}\nSQL Query:",
        "stream": False
    }

    try:
        print(f"Sending request to Ollama for: {user_question}...")
        response = requests.post(url, json=payload)
        response.raise_for_status()
        result = response.json()
        sql_query = result['response'].strip().replace("```sql", "").replace("```", "")
        print(f"AI generated: {sql_query}")
        return sql_query
    except Exception as e:
        return f"Error connecting to AI: {e}"