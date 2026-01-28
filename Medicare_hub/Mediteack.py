import tkinter as tk
from tkinter import messagebox
import sqlite3
import os
import re
from datetime import datetime

# ---------------- DATABASE SETUP -----------------
conn = sqlite3.connect("meditrack.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS users (
    username TEXT PRIMARY KEY,
    password TEXT,
    role TEXT
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS patients (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    age INTEGER,
    gender TEXT,
    disease TEXT,
    status TEXT
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS appointments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    patient_id INTEGER,
    doctor TEXT,
    date TEXT,
    notes TEXT
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS billing (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    patient_id INTEGER,
    consultation REAL,
    medicine REAL,
    tax REAL,
    total REAL
)
""")

cursor.execute("INSERT OR IGNORE INTO users VALUES ('admin','admin','Admin')")
cursor.execute("INSERT OR IGNORE INTO users VALUES ('reception','123','Receptionist')")
cursor.execute("INSERT OR IGNORE INTO users VALUES ('doctor','123','Doctor')")
conn.commit()

# ---------------- EXCEPTIONS -----------------
class AccessDeniedError(Exception):
    pass

# ---------------- OOP CLASSES -----------------
class Person:
    def __init__(self, name):
        self.name = name

class Patient(Person):
    def __init__(self, name, age, gender, disease, status):
        super().__init__(name)
        self.age = age
        self.gender = gender
        self.disease = disease
        self.status = status

class Billing:
    def calculate_total(self, consult, med, tax=0.05):
        return consult + med + (consult + med) * tax

# ---------------- FILE HANDLING -----------------
def save_invoice(patient_name, total):
    if not os.path.exists("invoices"):
        os.mkdir("invoices")
    filename = f"invoices/invoice_{patient_name}.txt"
    with open(filename, "w") as f:
        f.write(f"Patient: {patient_name}\n")
        f.write(f"Date: {datetime.now()}\n")
        f.write(f"Total Bill: ₹{total}")

# ---------------- GUI -----------------
root = tk.Tk()
root.title("MediTrack")
root.geometry("400x400")

current_role = None

# ---------------- LOGIN -----------------
def login():
    global current_role
    u = ent_user.get()
    p = ent_pass.get()
    cursor.execute("SELECT role FROM users WHERE username=? AND password=?", (u, p))
    data = cursor.fetchone()
    if data:
        current_role = data[0]
        messagebox.showinfo("Success", f"Logged in as {current_role}")
        login_frame.pack_forget()
        menu_frame.pack()
    else:
        messagebox.showerror("Error", "Invalid Login")

login_frame = tk.Frame(root)
login_frame.pack()

tk.Label(login_frame, text="Username").pack()
ent_user = tk.Entry(login_frame)
ent_user.pack()

tk.Label(login_frame, text="Password").pack()
ent_pass = tk.Entry(login_frame, show="*")
ent_pass.pack()

tk.Button(login_frame, text="Login", command=login).pack(pady=10)

# ---------------- MAIN MENU -----------------
menu_frame = tk.Frame(root)

def check_access(allowed):
    if current_role not in allowed:
        raise AccessDeniedError("Access Denied")

# ---------------- PATIENT -----------------
def add_patient():
    try:
        check_access(["Admin", "Receptionist"])
        cursor.execute("INSERT INTO patients(name,age,gender,disease,status) VALUES (?,?,?,?,?)",
                       (ent_name.get(), int(ent_age.get()), ent_gender.get(), ent_disease.get(), ent_status.get()))
        conn.commit()
        messagebox.showinfo("Saved", "Patient Added")
    except ValueError:
        messagebox.showerror("Error", "Invalid Age")
    except AccessDeniedError as e:
        messagebox.showerror("Denied", str(e))

patient_frame = tk.Frame(root)

def open_patient():
    patient_frame.pack()

menu_frame.pack()
tk.Button(menu_frame, text="Add Patient", command=open_patient).pack()

# Patient Form
tk.Label(patient_frame, text="Name").pack()
ent_name = tk.Entry(patient_frame)
ent_name.pack()

tk.Label(patient_frame, text="Age").pack()
ent_age = tk.Entry(patient_frame)
ent_age.pack()

tk.Label(patient_frame, text="Gender").pack()
ent_gender = tk.Entry(patient_frame)
ent_gender.pack()

tk.Label(patient_frame, text="Disease").pack()
ent_disease = tk.Entry(patient_frame)
ent_disease.pack()

tk.Label(patient_frame, text="Status (Follow-up/New)").pack()
ent_status = tk.Entry(patient_frame)
ent_status.pack()

tk.Button(patient_frame, text="Save Patient", command=add_patient).pack(pady=5)

# ---------------- BILLING -----------------
def generate_bill():
    try:
        check_access(["Admin", "Receptionist"])
        pid = int(ent_pid.get())
        consult = float(ent_consult.get())
        med = float(ent_med.get())
        total = Billing().calculate_total(consult, med)
        cursor.execute("INSERT INTO billing(patient_id,consultation,medicine,tax,total) VALUES (?,?,?,?,?)",
                       (pid, consult, med, 0.05, total))
        conn.commit()
        cursor.execute("SELECT name FROM patients WHERE id=?", (pid,))
        pname = cursor.fetchone()[0]
        save_invoice(pname, total)
        messagebox.showinfo("Bill", f"Total: ₹{total}")
    except Exception:
        messagebox.showerror("Error", "Billing Failed")

billing_frame = tk.Frame(root)

def open_billing():
    billing_frame.pack()

tk.Button(menu_frame, text="Billing", command=open_billing).pack()

tk.Label(billing_frame, text="Patient ID").pack()
ent_pid = tk.Entry(billing_frame)
ent_pid.pack()

tk.Label(billing_frame, text="Consultation Fee").pack()
ent_consult = tk.Entry(billing_frame)
ent_consult.pack()

tk.Label(billing_frame, text="Medicine Fee").pack()
ent_med = tk.Entry(billing_frame)
ent_med.pack()

tk.Button(billing_frame, text="Generate Bill", command=generate_bill).pack(pady=5)

# ---------------- APPOINTMENT / DOCTOR VISIT -----------------
# Doctor can add visit notes, Admin/Receptionist can add appointment

def add_appointment():
    try:
        check_access(["Admin", "Receptionist"])
        pid = int(ent_ap_pid.get())
        cursor.execute(
            "INSERT INTO appointments(patient_id,doctor,date,notes) VALUES (?,?,?,?)",
            (pid, ent_doctor.get(), ent_date.get(), ent_notes.get())
        )
        conn.commit()
        messagebox.showinfo("Success", "Appointment Added")
    except Exception:
        messagebox.showerror("Error", "Failed to add appointment")

appointment_frame = tk.Frame(root)

def open_appointment():
    appointment_frame.pack()

tk.Button(menu_frame, text="Add Appointment", command=open_appointment).pack(pady=5)

tk.Label(appointment_frame, text="Patient ID").pack()
ent_ap_pid = tk.Entry(appointment_frame)
ent_ap_pid.pack()

tk.Label(appointment_frame, text="Doctor Name").pack()
ent_doctor = tk.Entry(appointment_frame)
ent_doctor.pack()

tk.Label(appointment_frame, text="Date (YYYY-MM-DD)").pack()
ent_date = tk.Entry(appointment_frame)
ent_date.pack()

tk.Label(appointment_frame, text="Visit Notes").pack()
ent_notes = tk.Entry(appointment_frame)
ent_notes.pack()

tk.Button(appointment_frame, text="Save Appointment", command=add_appointment).pack(pady=5)

# ---------------- VIEW APPOINTMENT HISTORY -----------------

def view_history():
    try:
        pid = int(ent_hist_pid.get())
        cursor.execute("SELECT doctor,date,notes FROM appointments WHERE patient_id=?", (pid,))
        rows = cursor.fetchall()
        history_text.delete(1.0, tk.END)
        if not rows:
            history_text.insert(tk.END, "No visits found")
        for r in rows:
            history_text.insert(tk.END, f"Doctor: {r[0]} | Date: {r[1]} | Notes: {r[2]}
")
    except ValueError:
        messagebox.showerror("Error", "Invalid Patient ID")

history_frame = tk.Frame(root)

def open_history():
    history_frame.pack()

tk.Button(menu_frame, text="View Visit History", command=open_history).pack(pady=5)

tk.Label(history_frame, text="Patient ID").pack()
ent_hist_pid = tk.Entry(history_frame)
ent_hist_pid.pack()

tk.Button(history_frame, text="Load History", command=view_history).pack()

history_text = tk.Text(history_frame, height=8, width=45)
history_text.pack()

# ---------------- DOCTOR DASHBOARD -----------------

def doctor_dashboard():
    try:
        check_access(["Doctor"])
        dash = tk.Toplevel(root)
        dash.title("Doctor Dashboard")
        cursor.execute("SELECT p.name,a.date,a.notes FROM patients p JOIN appointments a ON p.id=a.patient_id")
        for row in cursor.fetchall():
            tk.Label(dash, text=f"Patient: {row[0]} | Date: {row[1]} | Notes: {row[2]}").pack(anchor='w')
    except AccessDeniedError as e:
        messagebox.showerror("Denied", str(e))

tk.Button(menu_frame, text="Doctor Dashboard", command=doctor_dashboard).pack(pady=5)

# ---------------- REGEX REPORT -----------------
def followup_report():
    cursor.execute("SELECT name,status FROM patients")
    result = cursor.fetchall()
    matches = [p[0] for p in result if re.search(r"follow", p[1], re.I)]
    messagebox.showinfo("Follow-up Patients", "\n".join(matches))

tk.Button(menu_frame, text="Follow-up Report", command=followup_report).pack(pady=5)

root.mainloop()
conn.close()