import tkinter as tk
from tkinter import messagebox, scrolledtext
import sqlite3
import os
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
    name TEXT NOT NULL,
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
    notes TEXT,
    FOREIGN KEY (patient_id) REFERENCES patients(id)
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS billing (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    patient_id INTEGER,
    consultation REAL,
    medicine REAL,
    tax REAL,
    total REAL,
    FOREIGN KEY (patient_id) REFERENCES patients(id)
)
""")

# Default users (only insert if not exists)
cursor.execute("INSERT OR IGNORE INTO users VALUES ('admin','admin','Admin')")
cursor.execute("INSERT OR IGNORE INTO users VALUES ('reception','123','Receptionist')")
cursor.execute("INSERT OR IGNORE INTO users VALUES ('doctor','123','Doctor')")
conn.commit()

# ---------------- OOP CLASSES -----------------
class Billing:
    @staticmethod
    def calculate_total(consult, med, tax_rate=0.05):
        return consult + med + (consult + med) * tax_rate

# ---------------- FILE HANDLING -----------------
def save_invoice(patient_name, total):
    if not os.path.exists("invoices"):
        os.makedirs("invoices")
    filename = f"invoices/invoice_{patient_name.replace(' ', '_')}_{datetime.now().strftime('%Y%m%d_%H%M')}.txt"
    with open(filename, "w", encoding="utf-8") as f:
        f.write(f"MediTrack Invoice\n")
        f.write(f"Patient: {patient_name}\n")
        f.write(f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M')}\n")
        f.write(f"Total Bill: ₹{total:.2f}\n")
    return filename

# ---------------- GUI SETUP -----------------
root = tk.Tk()
root.title("MediTrack - Hospital Management")
root.geometry("520x580")
root.resizable(False, False)

current_role = None
current_frame = None

def show_frame(frame):
    global current_frame
    if current_frame:
        current_frame.pack_forget()
    frame.pack(padx=20, pady=20, fill="both", expand=True)
    current_frame = frame

# ---------------- REGISTER -----------------
register_frame = tk.Frame(root)

tk.Label(register_frame, text="MediTrack Registration", font=("Arial", 16, "bold")).pack(pady=20)

tk.Label(register_frame, text="Username").pack()
ent_reg_user = tk.Entry(register_frame, width=30)
ent_reg_user.pack(pady=5)

tk.Label(register_frame, text="Password").pack()
ent_reg_pass = tk.Entry(register_frame, show="*", width=30)
ent_reg_pass.pack(pady=5)

tk.Label(register_frame, text="Role").pack()
role_var = tk.StringVar(value="Receptionist")
role_menu = tk.OptionMenu(register_frame, role_var, "Admin", "Receptionist", "Doctor")
role_menu.config(width=25)
role_menu.pack(pady=5)

def register():
    u = ent_reg_user.get().strip()
    p = ent_reg_pass.get().strip()
    r = role_var.get()

    if not u or not p:
        messagebox.showwarning("Input Error", "Please enter username and password")
        return

    try:
        cursor.execute("INSERT INTO users (username, password, role) VALUES (?, ?, ?)", (u, p, r))
        conn.commit()
        messagebox.showinfo("Success", "Registration successful. Please login.")
        ent_reg_user.delete(0, tk.END)
        ent_reg_pass.delete(0, tk.END)
        show_frame(login_frame)
    except sqlite3.IntegrityError:
        messagebox.showerror("Error", "Username already exists")
    except Exception as e:
        messagebox.showerror("Error", str(e))

tk.Button(register_frame, text="Register", command=register, width=15).pack(pady=10)
tk.Button(register_frame, text="Already have an account? Login", command=lambda: show_frame(login_frame)).pack(pady=5)

# ---------------- LOGIN -----------------
login_frame = tk.Frame(root)

tk.Label(login_frame, text="MediTrack Login", font=("Arial", 16, "bold")).pack(pady=20)

tk.Label(login_frame, text="Username").pack()
ent_user = tk.Entry(login_frame, width=30)
ent_user.pack(pady=5)

tk.Label(login_frame, text="Password").pack()
ent_pass = tk.Entry(login_frame, show="*", width=30)
ent_pass.pack(pady=5)

def login():
    global current_role
    u = ent_user.get().strip()
    p = ent_pass.get().strip()

    if not u or not p:
        messagebox.showwarning("Input Error", "Please enter username and password")
        return

    cursor.execute("SELECT role FROM users WHERE username=? AND password=?", (u, p))
    data = cursor.fetchone()

    if data:
        current_role = data[0]
        messagebox.showinfo("Success", f"Logged in as {current_role}")
        ent_user.delete(0, tk.END)
        ent_pass.delete(0, tk.END)
        show_frame(menu_frame)
    else:
        messagebox.showerror("Login Failed", "Invalid username or password")

tk.Button(login_frame, text="Login", command=login, width=15).pack(pady=10)
tk.Button(login_frame, text="Don't have an account? Register", command=lambda: show_frame(register_frame)).pack(pady=5)

# ---------------- MAIN MENU -----------------
menu_frame = tk.Frame(root)

tk.Label(menu_frame, text="Main Menu", font=("Arial", 16, "bold")).pack(pady=15)

def check_access(allowed_roles):
    if current_role not in allowed_roles:
        raise PermissionError(f"Access denied. Only {', '.join(allowed_roles)} allowed.")

# Buttons with role checks inside commands
def open_add_patient():
    try:
        check_access(["Admin", "Receptionist"])
        show_frame(patient_frame)
    except PermissionError as e:
        messagebox.showerror("Access Denied", str(e))

def open_billing():
    try:
        check_access(["Admin", "Receptionist"])
        show_frame(billing_frame)
    except PermissionError as e:
        messagebox.showerror("Access Denied", str(e))

def open_appointment():
    try:
        check_access(["Admin", "Receptionist"])
        show_frame(appointment_frame)
    except PermissionError as e:
        messagebox.showerror("Access Denied", str(e))

def open_history():
    show_frame(history_frame)   # Doctor also can see history

def open_doctor_dashboard():
    try:
        check_access(["Doctor"])
        doctor_dashboard_window()
    except PermissionError as e:
        messagebox.showerror("Access Denied", str(e))

def open_followup_report():
    followup_report()

tk.Button(menu_frame, text="Add New Patient", command=open_add_patient, width=25).pack(pady=8)
tk.Button(menu_frame, text="Generate Bill", command=open_billing, width=25).pack(pady=8)
tk.Button(menu_frame, text="Add Appointment / Visit", command=open_appointment, width=25).pack(pady=8)
tk.Button(menu_frame, text="View Patient Visit History", command=open_history, width=25).pack(pady=8)
tk.Button(menu_frame, text="Doctor Dashboard", command=open_doctor_dashboard, width=25).pack(pady=8)
tk.Button(menu_frame, text="Follow-up Patients Report", command=open_followup_report, width=25).pack(pady=8)

def logout():
    global current_role
    current_role = None
    ent_user.delete(0, tk.END)
    ent_pass.delete(0, tk.END)
    show_frame(login_frame)

tk.Button(menu_frame, text="Logout", command=logout, bg="#ff6666", fg="white", width=25).pack(pady=30)

# ---------------- PATIENT FORM -----------------
patient_frame = tk.Frame(root)

tk.Label(patient_frame, text="Add New Patient", font=("Arial", 14, "bold")).pack(pady=10)

entries_patient = {}
labels = ["Name", "Age", "Gender", "Disease", "Status (New/Follow-up)"]
for lbl in labels:
    tk.Label(patient_frame, text=lbl).pack(anchor="w")
    e = tk.Entry(patient_frame, width=40)
    e.pack(pady=3)
    entries_patient[lbl] = e

def add_patient():
    try:
        name = entries_patient["Name"].get().strip()
        try:
            age = int(entries_patient["Age"].get())
        except ValueError:
            raise ValueError("Age must be a valid number")
            
        gender = entries_patient["Gender"].get().strip()
        disease = entries_patient["Disease"].get().strip()
        status = entries_patient["Status (New/Follow-up)"].get().strip()

        if not name:
            raise ValueError("Name is required")
        if age < 0:
            raise ValueError("Age cannot be negative")

        cursor.execute(
            "INSERT INTO patients (name, age, gender, disease, status) VALUES (?,?,?,?,?)",
            (name, age, gender, disease, status)
        )
        conn.commit()
        messagebox.showinfo("Success", f"Patient {name} added (ID: {cursor.lastrowid})")

        # Clear fields
        for e in entries_patient.values():
            e.delete(0, tk.END)

    except ValueError as ve:
        messagebox.showerror("Input Error", str(ve))
    except Exception as e:
        messagebox.showerror("Database Error", str(e))

tk.Button(patient_frame, text="Save Patient", command=add_patient, width=15).pack(pady=15)
tk.Button(patient_frame, text="Back", command=lambda: show_frame(menu_frame)).pack()

# ---------------- BILLING -----------------
billing_frame = tk.Frame(root)

tk.Label(billing_frame, text="Generate Bill", font=("Arial", 14, "bold")).pack(pady=10)

tk.Label(billing_frame, text="Patient ID").pack(anchor="w")
ent_pid = tk.Entry(billing_frame, width=40)
ent_pid.pack(pady=3)

tk.Label(billing_frame, text="Consultation Fee (₹)").pack(anchor="w")
ent_consult = tk.Entry(billing_frame, width=40)
ent_consult.pack(pady=3)

tk.Label(billing_frame, text="Medicine Fee (₹)").pack(anchor="w")
ent_med = tk.Entry(billing_frame, width=40)
ent_med.pack(pady=3)

def generate_bill():
    try:
        pid = int(ent_pid.get())
        consult = float(ent_consult.get() or 0)
        med = float(ent_med.get() or 0)

        cursor.execute("SELECT name FROM patients WHERE id=?", (pid,))
        result = cursor.fetchone()
        if not result:
            raise ValueError("Patient ID not found")

        patient_name = result[0]
        total = Billing.calculate_total(consult, med)

        cursor.execute(
            "INSERT INTO billing (patient_id, consultation, medicine, tax, total) VALUES (?,?,?,?,?)",
            (pid, consult, med, 0.05, total)
        )
        conn.commit()

        invoice_path = save_invoice(patient_name, total)
        messagebox.showinfo("Bill Generated", f"Total: ₹{total:.2f}\nSaved to: {invoice_path}")

        ent_pid.delete(0, tk.END)
        ent_consult.delete(0, tk.END)
        ent_med.delete(0, tk.END)

    except ValueError as ve:
        messagebox.showerror("Error", str(ve))
    except Exception as e:
        messagebox.showerror("Error", f"Billing failed:\n{str(e)}")

tk.Button(billing_frame, text="Generate Bill", command=generate_bill, width=15).pack(pady=15)
tk.Button(billing_frame, text="Back", command=lambda: show_frame(menu_frame)).pack()

# ---------------- APPOINTMENT -----------------
appointment_frame = tk.Frame(root)

tk.Label(appointment_frame, text="Add Appointment / Visit Notes", font=("Arial", 14, "bold")).pack(pady=10)

tk.Label(appointment_frame, text="Patient ID").pack(anchor="w")
ent_ap_pid = tk.Entry(appointment_frame, width=40)
ent_ap_pid.pack(pady=3)

tk.Label(appointment_frame, text="Doctor Name").pack(anchor="w")
ent_doctor = tk.Entry(appointment_frame, width=40)
ent_doctor.pack(pady=3)

tk.Label(appointment_frame, text="Date (YYYY-MM-DD)").pack(anchor="w")
ent_date = tk.Entry(appointment_frame, width=40)
ent_date.pack(pady=3)

tk.Label(appointment_frame, text="Notes").pack(anchor="w")
ent_notes = tk.Text(appointment_frame, height=5, width=37)
ent_notes.pack(pady=3)

def add_appointment():
    try:
        pid = int(ent_ap_pid.get())
        doctor = ent_doctor.get().strip()
        date_str = ent_date.get().strip()
        notes = ent_notes.get("1.0", tk.END).strip()

        if not doctor:
            raise ValueError("Doctor Name is required")

        # Basic date validation
        datetime.strptime(date_str, "%Y-%m-%d")

        cursor.execute("SELECT id FROM patients WHERE id=?", (pid,))
        if not cursor.fetchone():
            raise ValueError("Patient ID not found in database")

        cursor.execute(
            "INSERT INTO appointments (patient_id, doctor, date, notes) VALUES (?,?,?,?)",
            (pid, doctor, date_str, notes)
        )
        conn.commit()
        messagebox.showinfo("Success", "Appointment / Visit saved")

        ent_ap_pid.delete(0, tk.END)
        ent_doctor.delete(0, tk.END)
        ent_date.delete(0, tk.END)
        ent_notes.delete("1.0", tk.END)

    except ValueError as ve:
        err_msg = str(ve)
        if "invalid literal" in err_msg or "time data" in err_msg:
            messagebox.showerror("Error", "Invalid Patient ID or Date format (use YYYY-MM-DD)")
        else:
            messagebox.showerror("Error", err_msg)
    except Exception as e:
        messagebox.showerror("Database Error", str(e))

tk.Button(appointment_frame, text="Save", command=add_appointment, width=15).pack(pady=10)
tk.Button(appointment_frame, text="Back", command=lambda: show_frame(menu_frame)).pack()

# ---------------- VISIT HISTORY -----------------
history_frame = tk.Frame(root)

tk.Label(history_frame, text="Patient Visit History", font=("Arial", 14, "bold")).pack(pady=10)

tk.Label(history_frame, text="Patient ID").pack(anchor="w")
ent_hist_pid = tk.Entry(history_frame, width=40)
ent_hist_pid.pack(pady=5)

history_text = scrolledtext.ScrolledText(history_frame, height=12, width=50, wrap=tk.WORD)
history_text.pack(pady=10)

def view_history():
    try:
        pid = int(ent_hist_pid.get())
        cursor.execute(
            "SELECT doctor, date, notes FROM appointments WHERE patient_id = ? ORDER BY date DESC",
            (pid,)
        )
        rows = cursor.fetchall()

        history_text.delete("1.0", tk.END)
        if not rows:
            history_text.insert(tk.END, "No visit records found for this patient.")
            return

        for doctor, date, notes in rows:
            history_text.insert(tk.END, f"Date: {date} | Doctor: {doctor}\n")
            history_text.insert(tk.END, f"Notes: {notes or '-'}\n")
            history_text.insert(tk.END, "-"*50 + "\n")

    except ValueError:
        messagebox.showerror("Error", "Enter valid Patient ID (number)")
    except Exception as e:
        messagebox.showerror("Error", str(e))

tk.Button(history_frame, text="Load History", command=view_history, width=15).pack(pady=5)
tk.Button(history_frame, text="Back", command=lambda: show_frame(menu_frame)).pack()

# ---------------- DOCTOR DASHBOARD -----------------
def doctor_dashboard_window():
    dash = tk.Toplevel(root)
    dash.title("Doctor Dashboard")
    dash.geometry("600x500")

    tk.Label(dash, text="Recent / Upcoming Visits", font=("Arial", 14, "bold")).pack(pady=10)

    text = scrolledtext.ScrolledText(dash, height=20, width=65)
    text.pack(padx=10, pady=10, fill="both", expand=True)

    try:
        cursor.execute("""
            SELECT p.name, a.date, a.doctor, a.notes
            FROM patients p
            JOIN appointments a ON p.id = a.patient_id
            ORDER BY a.date DESC
            LIMIT 30
        """)
        rows = cursor.fetchall()

        if not rows:
            text.insert(tk.END, "No appointments found.")
        else:
            for name, date, doctor, notes in rows:
                text.insert(tk.END, f"{date} | {name} | Dr. {doctor}\n")
                text.insert(tk.END, f"   {notes or 'No notes'}\n")
                text.insert(tk.END, "─"*60 + "\n")

    except Exception as e:
        text.insert(tk.END, f"Error loading data: {e}")

    tk.Button(dash, text="Close", command=dash.destroy).pack(pady=10)

# ---------------- FOLLOW-UP REPORT -----------------
def followup_report():
    try:
        cursor.execute("SELECT name, status FROM patients WHERE status LIKE '%follow%' OR status LIKE '%Follow%'")
        rows = cursor.fetchall()

        if not rows:
            messagebox.showinfo("Follow-up Report", "No patients with follow-up status found.")
            return

        names = [f"• {name}" for name, _ in rows]
        messagebox.showinfo("Follow-up Patients", "\n".join(names))
    except Exception as e:
        messagebox.showerror("Error", str(e))

# ---------------- START -----------------
show_frame(register_frame)

# Clean exit
def on_closing():
    if messagebox.askokcancel("Quit", "Do you want to quit MediTrack?"):
        conn.close()
        root.destroy()

root.protocol("WM_DELETE_WINDOW", on_closing)
root.mainloop()