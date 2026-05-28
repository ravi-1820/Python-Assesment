import tkinter as tk
from tkinter import messagebox
from tkinter import scrolledtext
import sqlite3
import os

# ==========================================
# DATABASE CLASS
# ==========================================
class HospitalDB:
    # Function connect to database
    def connect_db(self):
        self.connection = sqlite3.connect("meditrack.db")
        self.cursor = self.connection.cursor()

    # Function setup tables
    def setup_tables(self):
        self.cursor.execute("CREATE TABLE IF NOT EXISTS users (username TEXT, password TEXT, role TEXT)")
        self.cursor.execute("CREATE TABLE IF NOT EXISTS patients (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT, age INTEGER, gender TEXT, disease TEXT, status TEXT)")
        self.cursor.execute("CREATE TABLE IF NOT EXISTS appointments (id INTEGER PRIMARY KEY AUTOINCREMENT, patient_id INTEGER, doctor TEXT, date TEXT, notes TEXT)")
        self.cursor.execute("CREATE TABLE IF NOT EXISTS billing (id INTEGER PRIMARY KEY AUTOINCREMENT, patient_id INTEGER, consultation REAL, medicine REAL, tax REAL, total REAL)")
        
        # Delete old default users so we don't add them multiple times
        self.cursor.execute("DELETE FROM users WHERE username='admin'")
        self.cursor.execute("DELETE FROM users WHERE username='reception'")
        self.cursor.execute("DELETE FROM users WHERE username='doctor'")
        
        # Insert default users
        self.cursor.execute("INSERT INTO users VALUES ('admin', 'admin', 'Admin')")
        self.cursor.execute("INSERT INTO users VALUES ('reception', '123', 'Receptionist')")
        self.cursor.execute("INSERT INTO users VALUES ('doctor', '123', 'Doctor')")
        self.connection.commit()

# Create OOP Object
db = HospitalDB()
db.connect_db()
db.setup_tables()

# ==========================================
# HELPER FUNCTIONS
# ==========================================
def make_title(screen, text):
    label = tk.Label(screen, text=text, font=("Arial", 16, "bold"))
    label.pack(pady=15)

def make_label(screen, text):
    label = tk.Label(screen, text=text)
    label.pack()

def make_entry(screen, is_secret=False):
    if is_secret == True:
        box = tk.Entry(screen, show="*", width=35)
    else:
        box = tk.Entry(screen, width=35)
    box.pack(pady=3)
    return box


# ==========================================
# MAIN WINDOW SETUP
# ==========================================
window = tk.Tk()
window.title("Hospital Management System")
window.geometry("520x680")

# Global variables
current_user_role = ""
active_screen = None

# Simple function to change screens
def change_screen(new_screen):
    global active_screen
    if active_screen != None:
        active_screen.pack_forget() # Hide old screen
    new_screen.pack(padx=20, pady=20, fill="both", expand=True) # Show new
    active_screen = new_screen

# Functions to go screens
def go_to_login():
    change_screen(login_screen)

def go_to_register():
    change_screen(register_screen)

def go_to_menu():
    change_screen(menu_screen)

def go_to_patient():
    if current_user_role == "Admin" or current_user_role == "Receptionist":
        change_screen(patient_screen)
    else:
        messagebox.showerror("Error", "You are not allowed.")

def go_to_billing():
    if current_user_role == "Admin" or current_user_role == "Receptionist":
        change_screen(billing_screen)
    else:
        messagebox.showerror("Error", "You are not allowed.")

def go_to_appointment():
    if current_user_role == "Admin" or current_user_role == "Receptionist":
        change_screen(appointment_screen)
    else:
        messagebox.showerror("Error", "You are not allowed.")

def go_to_history():
    change_screen(history_screen)

def logout():
    global current_user_role
    current_user_role = ""
    go_to_login()


# ==========================================
# ALL SCREENS (Frames)
# ==========================================
login_screen = tk.Frame(window)
register_screen = tk.Frame(window)
menu_screen = tk.Frame(window)
patient_screen = tk.Frame(window)
billing_screen = tk.Frame(window)
appointment_screen = tk.Frame(window)
history_screen = tk.Frame(window)


# ---------------- LOGIN SCREEN ----------------
make_title(login_screen, "MediTrack Login")

make_label(login_screen, "Username")
login_user_box = make_entry(login_screen)

make_label(login_screen, "Password")
login_pass_box = make_entry(login_screen, is_secret=True)

def try_login():
    global current_user_role
    username = login_user_box.get()
    password = login_pass_box.get()

    if username == "" or password == "":
        messagebox.showwarning("Error", "Fill all fields")
        return

    db.cursor.execute("SELECT role FROM users WHERE username=? AND password=?", (username, password))
    result = db.cursor.fetchone()

    if result != None:
        current_user_role = result[0]
        messagebox.showinfo("Success", "Welcome " + current_user_role)
        # Clear boxes
        login_user_box.delete(0, tk.END)
        login_pass_box.delete(0, tk.END)
        go_to_menu()
    else:
        messagebox.showerror("Error", "Wrong details")

tk.Button(login_screen, text="Login", command=try_login, width=15).pack(pady=10)
tk.Button(login_screen, text="Create Account", command=go_to_register).pack()


# ---------------- REGISTER SCREEN ----------------
make_title(register_screen, "Create Account")

make_label(register_screen, "Username")
reg_user_box = make_entry(register_screen)

make_label(register_screen, "Password")
reg_pass_box = make_entry(register_screen, is_secret=True)

make_label(register_screen, "Role")
reg_role_var = tk.StringVar(value="Receptionist")
tk.OptionMenu(register_screen, reg_role_var, "Admin", "Receptionist", "Doctor").pack(pady=5)

def try_register():
    username = reg_user_box.get()
    password = reg_pass_box.get()
    role = reg_role_var.get()

    if username == "" or password == "":
        messagebox.showwarning("Error", "Fill all fields")
        return

    # Check if username exists
    db.cursor.execute("SELECT * FROM users WHERE username=?", (username,))
    if db.cursor.fetchone() != None:
        messagebox.showerror("Error", "Username already taken")
        return

    db.cursor.execute("INSERT INTO users VALUES (?, ?, ?)", (username, password, role))
    db.connection.commit()
    messagebox.showinfo("Success", "Account Created")
    go_to_login()

tk.Button(register_screen, text="Register", command=try_register, width=15).pack(pady=10)
tk.Button(register_screen, text="Back to Login", command=go_to_login).pack()


# ---------------- MAIN MENU SCREEN ----------------
make_title(menu_screen, "Main Menu")

tk.Button(menu_screen, text="Add Patient", command=go_to_patient, width=25).pack(pady=8)
tk.Button(menu_screen, text="Generate Bill", command=go_to_billing, width=25).pack(pady=8)
tk.Button(menu_screen, text="Add Appointment", command=go_to_appointment, width=25).pack(pady=8)
tk.Button(menu_screen, text="Patient History", command=go_to_history, width=25).pack(pady=8)

def show_doctor_dashboard():
    if current_user_role != "Doctor":
        messagebox.showerror("Error", "Only Doctor can view this")
        return
        
    db.cursor.execute("SELECT p.name, a.date, a.doctor, a.notes FROM patients p JOIN appointments a ON p.id = a.patient_id")
    records = db.cursor.fetchall()
    
    msg = "All Appointments:\n\n"
    for r in records:
        msg = msg + r[1] + " | " + r[0] + " | Dr: " + r[2] + "\nNotes: " + r[3] + "\n\n"
        
    messagebox.showinfo("Doctor Dashboard", msg)

tk.Button(menu_screen, text="Doctor Dashboard", command=show_doctor_dashboard, width=25).pack(pady=8)

def show_followup():
    db.cursor.execute("SELECT name FROM patients WHERE status='Follow-up'")
    records = db.cursor.fetchall()
    
    msg = "Follow-up Patients:\n\n"
    for r in records:
        msg = msg + "- " + r[0] + "\n"
        
    messagebox.showinfo("Follow-up Report", msg)

tk.Button(menu_screen, text="Follow-up Report", command=show_followup, width=25).pack(pady=8)

tk.Button(menu_screen, text="Logout", command=logout, bg="red", fg="white", width=25).pack(pady=20)

# ---------------- ADD PATIENT SCREEN ----------------
make_title(patient_screen, "Add New Patient")

make_label(patient_screen, "Patient Name")
pat_name_box = make_entry(patient_screen)

make_label(patient_screen, "Age")
pat_age_box = make_entry(patient_screen)

make_label(patient_screen, "Gender")
pat_gender_box = make_entry(patient_screen)

make_label(patient_screen, "Disease")
pat_disease_box = make_entry(patient_screen)

make_label(patient_screen, "Status (New / Follow-up)")
pat_status_box = make_entry(patient_screen)

def save_patient():
    name = pat_name_box.get()
    age = pat_age_box.get()
    gender = pat_gender_box.get()
    disease = pat_disease_box.get()
    status = pat_status_box.get()

    if name == "" or age == "":
        messagebox.showerror("Error", "Name and Age are required")
        return

    db.cursor.execute("INSERT INTO patients (name, age, gender, disease, status) VALUES (?, ?, ?, ?, ?)", (name, age, gender, disease, status))
    db.connection.commit()
    messagebox.showinfo("Success", "Patient Saved")

    # Clear boxes
    pat_name_box.delete(0, tk.END)
    pat_age_box.delete(0, tk.END)
    pat_gender_box.delete(0, tk.END)
    pat_disease_box.delete(0, tk.END)
    pat_status_box.delete(0, tk.END)

tk.Button(patient_screen, text="Save Patient", command=save_patient, width=15).pack(pady=15)
tk.Button(patient_screen, text="Back", command=go_to_menu).pack()


# ---------------- BILLING SCREEN ----------------
make_title(billing_screen, "Create Bill")

make_label(billing_screen, "Patient ID")
bill_id_box = make_entry(billing_screen)

make_label(billing_screen, "Consultation Fee")
bill_consult_box = make_entry(billing_screen)

make_label(billing_screen, "Medicine Fee")
bill_med_box = make_entry(billing_screen)

def save_bill():
    try:
        pat_id = int(bill_id_box.get())
        consult = float(bill_consult_box.get())
        med = float(bill_med_box.get())
        
        # Simple calculation example
        class BillCalculator:
            def calculate(self, c, m):
                tax = (c + m) * 0.05
                return c + m + tax
                
        calculator = BillCalculator()
        total = calculator.calculate(consult, med)
        
        db.cursor.execute("INSERT INTO billing (patient_id, consultation, medicine, tax, total) VALUES (?, ?, ?, 0.05, ?)", (pat_id, consult, med, total))
        db.connection.commit()
        
        # Save file
        if not os.path.exists("invoices"):
            os.makedirs("invoices")
        f = open("invoices/bill_" + str(pat_id) + ".txt", "w")
        f.write("Bill Total: Rs. " + str(total))
        f.close()
        
        messagebox.showinfo("Success", "Bill Saved. Total: Rs." + str(total))
    except:
        messagebox.showerror("Error", "Please enter numbers")

tk.Button(billing_screen, text="Save Bill", command=save_bill, width=15).pack(pady=15)
tk.Button(billing_screen, text="Back", command=go_to_menu).pack()


# ---------------- APPOINTMENT SCREEN ----------------
make_title(appointment_screen, "Add Appointment")

make_label(appointment_screen, "Patient ID")
app_id_box = make_entry(appointment_screen)

make_label(appointment_screen, "Doctor Name")
app_doc_box = make_entry(appointment_screen)

make_label(appointment_screen, "Date")
app_date_box = make_entry(appointment_screen)

make_label(appointment_screen, "Notes")
app_notes_box = tk.Text(appointment_screen, height=5, width=35)
app_notes_box.pack(pady=3)

def save_appointment():
    pat_id = app_id_box.get()
    doc = app_doc_box.get()
    date = app_date_box.get()
    notes = app_notes_box.get("1.0", tk.END).strip()

    db.cursor.execute("INSERT INTO appointments (patient_id, doctor, date, notes) VALUES (?, ?, ?, ?)", (pat_id, doc, date, notes))
    db.connection.commit()
    messagebox.showinfo("Success", "Appointment Saved")

tk.Button(appointment_screen, text="Save", command=save_appointment, width=15).pack(pady=10)
tk.Button(appointment_screen, text="Back", command=go_to_menu).pack()


# ---------------- HISTORY SCREEN ----------------
make_title(history_screen, "Patient History")

make_label(history_screen, "Patient ID")
hist_id_box = make_entry(history_screen)

history_text = scrolledtext.ScrolledText(history_screen, height=12, width=45)

def load_history():
    pat_id = hist_id_box.get()
    db.cursor.execute("SELECT doctor, date, notes FROM appointments WHERE patient_id=?", (pat_id,))
    records = db.cursor.fetchall()
    
    history_text.delete("1.0", tk.END)
    for r in records:
        history_text.insert(tk.END, "Date: " + r[1] + " | Dr: " + r[0] + "\nNotes: " + r[2] + "\n---\n")

tk.Button(history_screen, text="Load Data", command=load_history, width=15).pack(pady=5)
history_text.pack(pady=5)
tk.Button(history_screen, text="Back", command=go_to_menu).pack()

# ==========================================
# START APPLICATION
# ==========================================

# Start from login screen
change_screen(login_screen)
window.mainloop()
