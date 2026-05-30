import tkinter as tk
from tkinter import ttk,messagebox
import mysql.connector
from Qwen_SQL import generate_sql_query
import matplotlib.pyplot as plt

# global var to store last fetched data for visualization
last_fetched_data={"headers":[],"rows":[]}
def ask_database():
    global last_fetched_data
    # 1. get questions
    questions=entry.get()

    # 2. use qwen to get the sql command
    sql=generate_sql_query(questions)

    if "Error connecting" in sql or "Error" in sql:
        messagebox.showerror("System Error", f"AI Connection Failed:\n{sql}")
        return
    # 3. connect MySQL to run SQL
    try:
        db=mysql.connector.connect(
            host="localhost", user="root", password="sqlserver@2025", database="healthcare_db"
        )
        cursor=db.cursor()
        cursor.execute(sql)

    # 4. get results and column names
        data=cursor.fetchall()
        headers=[i[0] for i in cursor.description]
        db.close()

    # 5. store for the visualize button
        last_fetched_data["headers"]=headers
        last_fetched_data["rows"]=data

    # 6. clear the table and show the new data
        tree.delete(*tree.get_children())
        tree["columns"]= headers
        for h in headers:
            tree.heading(h, text=h)
            tree.column(h, width=120)
        for row in data:
            tree.insert("","end",values=row)
        
    
    except Exception as e:
        messagebox.showerror("Error",str(e))
def visualize_data():
    headers=last_fetched_data["headers"]
    rows=last_fetched_data["rows"]
    user_query = entry.get().lower()

    if not rows:
        messagebox.showwarning("No Data!, please Ask AI to get data first")
        return
    try:
        if len(rows) == 1:
            messagebox.showinfo("Info","Single value — no chart needed")
            return

        plt.figure(figsize=(10, 6))
        plt.figure(figsize=(10, 6))
# --- Case 1: Histogram (Distribution) ---
        #  only 1 numeric column (like Age)
        if len(headers) == 1:
            numeric_data = [float(row[0]) for row in rows]
            if len(numeric_data) > 1:
                plt.hist(numeric_data, bins='auto', color='#3498db', edgecolor='black')
                plt.title(f"Distribution of {headers[0]}")
                plt.xlabel(headers[0])
                plt.ylabel("Frequency")
            else:
                messagebox.showinfo("Info","Not enough data for histogram")
                return

        # --- Case 2: Bar or Pie Chart (Comparison) ---
        elif len(headers) == 2:
            labels = [str(row[0]) for row in rows]
            values = [float(row[1]) for row in rows]
            
            # Use Pie Chart ONLY if "share" is mentioned AND items are few (<= 5)
            if "share" in user_query and len(labels) <= 5:
                plt.pie(values, labels=labels, autopct='%1.1f%%', startangle=140)
                plt.title(f"Share of {headers[1]} by {headers[0]}")
            else:
                # Default to Bar Chart for everything else
                plt.bar(labels, values, color='#2ecc71')
                plt.title(f"{headers[1]} by {headers[0]}")
                plt.xticks(rotation=45, ha='right')

        plt.tight_layout()
        plt.show()

    except Exception as e:
        messagebox.showerror("Visual Error", f"Could not create chart: {e}")

# window
window=tk.Tk()
window.title("Healthcare AI")
window.geometry("900x600")
#input box 
entry=tk.Entry(window,width=70, font=("Arial", 12))
entry.pack(pady=20)
btn_frame = tk.Frame(window) # button layout
btn_frame.pack(pady=10)
# button
# table
tk.Button(btn_frame, text="Check", command=ask_database, 
          bg="#2196F3", fg="white", width=15).pack(side="left", padx=10)

# Visualize (Shows Chart)
tk.Button(btn_frame, text="Visualize", command=visualize_data, 
          bg="#FF9800", fg="white", width=15).pack(side="left", padx=10)
# result table
tree=ttk.Treeview(window,show='headings')
tree.pack(fill='both',expand=True,padx=20, pady=20)

window.mainloop()





