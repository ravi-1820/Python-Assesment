# EduTrack - Attendance Management System

# List to store all daily records
attendance_records = []

def mark_attendance():
    print("\n--- Mark Attendance ---")
    name = input("Enter Name: ")
    roll_no = input("Enter Roll No: ")
    course = input("Enter Course: ")
    date = input("Enter Date (DD-MM-YYYY): ")
    status = input("Enter Status (P for Present / A for Absent): ")

    # Input validation (Empty checks)
    if name == "" or roll_no == "" or course == "" or date == "" or status == "":
        print("Error: All fields are required.")
        return

    if status != 'P' and status != 'p' and status != 'A' and status != 'a':
        print("Error: Status must be P or A.")
        return

    # Check for duplicate entries
    for record in attendance_records:
        if record["roll_no"] == roll_no and record["date"] == date:
            print("Error: Attendance for this student on this date is already marked.")
            return

    # Create dictionary and store uppercase P/A
    if status == 'p':
        status = 'P'
    if status == 'a':
        status = 'A'

    record = {
        "name": name,
        "roll_no": roll_no,
        "course": course,
        "date": date,
        "status": status
    }

    # Add dictionary to our main list
    attendance_records.append(record)
    print("Attendance saved successfully!")

def view_student_report():
    print("\n--- Student Report ---")
    search_roll = input("Enter Roll No to search: ")
    
    total_days = 0
    present_days = 0

    # Go through list to count days
    for record in attendance_records:
        if record["roll_no"] == search_roll:
            total_days = total_days + 1
            if record["status"] == "P":
                present_days = present_days + 1
    
    if total_days == 0:
        print("No record found for this student.")
    else:
        absent_days = total_days - present_days
       
        # Percentage calculation
        attendance_percent = (present_days / total_days) * 100 
        print("\nReport for Roll No:", search_roll)
        print("Total Days:", total_days)
        print("Present Days:", present_days)
        print("Absent Days:", absent_days)
        print("Attendance Percentage:", attendance_percent, "%")
        
        # Defaulter check
        if attendance_percent < 75:
            print("*** ALERT: This student is a defaulter (below 75%) ***")

def view_class_report():
    print("\n--- Class Report ---")
    if len(attendance_records) == 0:
        print("No records available.")
        return
        
    # First, find all unique roll numbers
    unique_rolls = []
    for record in attendance_records:
        if record["roll_no"] not in unique_rolls:
            unique_rolls.append(record["roll_no"])
            
    # Print table header
    print("Roll No | Name | Total | Present | Absent | Percent | Defaulter")
    print("----------------------------------------------------------------")
    
    # Calculate and print stats for each unique student
    for roll in unique_rolls:
        total = 0
        present = 0
        student_name = ""
        
        # Go through the main list to count this student's data
        for record in attendance_records:
            if record["roll_no"] == roll:
                student_name = record["name"]
                total = total + 1
                if record["status"] == "P":
                    present = present + 1
                    
        absent = total - present
        percent = (present / total) * 100
        
        defaulter = "No"
        if percent < 75:
            defaulter = "Yes"
            
        # Print tabular format using basic print
        print(roll, "|", student_name, "|", total, "|", present, "|", absent, "|", percent, "% |", defaulter)

def main():
    print(" ----- Welcome to EduTrack System ------")
    while True:
        print("\n=== Main Menu ===")
        print("1. Mark Attendance")
        print("2. View Student Report")
        print("3. View Class Report")
        print("4. Exit")
        
        choice = input("Enter your choice: ")
        
        if choice == "1":
            mark_attendance()

        elif choice == "2":
            view_student_report()

        elif choice == "3":
            view_class_report()

        elif choice == "4":
            print("Exiting EduTrack. Goodbye!")
            break
        
        else:
            print("Invalid choice. Try again.")

# Start program
if __name__ == "__main__":
    main()
