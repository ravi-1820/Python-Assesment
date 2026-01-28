# ================================================
# EduTrack - Attendance Management System 
# ================================================

attendance_records = []  # List to store attendance as dictionaries


# --- Function to mark attendance ---
def mark_attendance():
    print("\n--- Mark Attendance ---")
    try:
        name = input("Enter Student Name: ").strip()
        roll_no = input("Enter Roll Number: ").strip()
        course = input("Enter Course: ").strip()
        date = input("Enter Date (DD-MM-YYYY): ").strip()
        status = input("Enter Status (P/A): ").strip().upper()

        # Input validations
        if not (name and roll_no and course and date and status):
            raise ValueError("All fields are required!")

        # Prevent duplicate entry for same date & roll number
        for record in attendance_records:
            if record['roll_no'] == roll_no and record['date'] == date:
                raise ValueError("Attendance already marked for this student on this date.")

        if status not in ['P', 'A']:
            raise ValueError("Invalid status! Please enter 'P' for Present or 'A' for Absent.")

        attendance_records.append({
            'name': name,
            'roll_no': roll_no,
            'course': course,
            'date': date,
            'status': status
        })

        print("✅ Attendance recorded successfully.")

    except ValueError as ve:
        print(f"❌ Error: {ve}")

    except Exception as e:
        print(f"⚠️ Unexpected Error: {e}")

# --- Function to view attendance for a specific student ---
def student_report():
    print("\n--- Student Attendance Report ---")
    try:
        roll_no = input("Enter Roll Number: ").strip()
        if not roll_no:
            raise ValueError("Roll number cannot be empty.")

        student_records = [r for r in attendance_records if r['roll_no'] == roll_no]

        if not student_records:
            raise LookupError("No records found for this student.")

        total_days = len(student_records)
        present_days = sum(1 for r in student_records if r['status'] == 'P')
        absent_days = total_days - present_days
        attendance_percent = (present_days / total_days) * 100

        print(f"\nReport for Roll No: {roll_no}")
        print(f"Total Days: {total_days}")
        print(f"Present: {present_days}")
        print(f"Absent: {absent_days}")
        print(f"Attendance %: {attendance_percent:.2f}%")

        if attendance_percent < 75:
            print("⚠️ Defaulter: Attendance below 75%!")

    except ValueError as ve:
        print(f"❌ Error: {ve}")

    except LookupError as le:
        print(f"⚠️ {le}")

    except Exception as e:
        print(f"⚠️ Unexpected Error: {e}")


# --- Function to view full class report ---
def class_report():
    print("\n--- Class Attendance Summary ---")
    try:
        if not attendance_records:
            raise LookupError("No attendance data available.")

        students = {}
        for r in attendance_records:
            roll = r['roll_no']
            if roll not in students:
                students[roll] = {'name': r['name'], 'total': 0, 'present': 0}
            students[roll]['total'] += 1
            if r['status'] == 'P':
                students[roll]['present'] += 1

        print(f"{'Roll No':<10}{'Name':<20}{'Total':<10}{'Present':<10}{'Absent':<10}{'Attendance%':<15}{'Defaulter':<10}")
        print("-" * 80)

        for roll, data in students.items():
            total = data['total']
            present = data['present']
            absent = total - present
            percent = (present / total) * 100
            defaulter = "YES" if percent < 75 else "NO"
            print(f"{roll:<10}{data['name']:<20}{total:<10}{present:<10}{absent:<10}{percent:<15.2f}{defaulter:<10}")

    except LookupError as le:
        print(f"⚠️ {le}")

    except Exception as e:
        print(f"⚠️ Unexpected Error: {e}")


# --- Main Menu with Exception Handling ---
def main():
    while True:
        try:
            print(" ----- Welcome to Bright Future Academy -----")
            print("\n===== EduTrack - Attendance Management System =====")
            print("1. Mark Attendance")
            print("2. View Student Report")
            print("3. View Class Report")
            print("4. Exit")

            choice = input("Enter your choice (1-4): ").strip()

            if choice == '1':
                mark_attendance()
            elif choice == '2':
                student_report()
            elif choice == '3':
                class_report()
            elif choice == '4':
                print("👋 Exiting EduTrack. Goodbye!")
                break
            else:
                print("❌ Invalid choice! Please select a valid option (1-4).")

        except KeyboardInterrupt:
            print("\n⚠️ Program interrupted by user. Exiting safely...")
            break

        except Exception as e:
            print(f"⚠️ Unexpected Error in Main Menu: {e}")


# --- Run the Program ---
if __name__ == "__main__":
    main()
