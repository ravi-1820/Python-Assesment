import fpdf
from fpdf import FPDF
import datetime

class PDF(FPDF):
    def header(self):
        self.set_font('helvetica', 'B', 15)
        self.cell(w=0, h=10, txt='TaskBuddy Project Report', border=0, align='C')
        self.ln(10)

    def footer(self):
        self.set_y(-15)
        self.set_font('helvetica', 'I', 8)
        self.cell(w=0, h=10, txt=f'Page {self.page_no()}', border=0, align='C')

pdf = PDF()
pdf.add_page()
pdf.set_font("helvetica", size=12)

content = """Project Overview:
----------------
TaskBuddy is a comprehensive Django-based task management web application created for TaskSprint. Its purpose is to allow small teams to effectively manage their tasks, collaborate on team boards, and track productivity.

Core Competencies Addressed:
1. Django & Web Concepts:
   - Built using Django's MVT (Model-View-Template) pattern.
   - Separate apps created: 'accounts' (for users) and 'tasks' (for boards and tickets).
   - Fully fledged URL routing with parameter passing.
   - Dynamic templates mapping HTML dynamically.

2. Full Stack Practical Skills:
   - A highly user-friendly interface built with Bootstrap 5.
   - Custom Authentication (Register, Login, Logout) and Role separation.
   - Dashboard displaying active assigned tasks, team lists, and personal tasks.
   - Dynamic Status Boards for Team Collaboration where tasks are categorized by (Pending, In Progress, Completed).
   - Notification functionalities simulated upon task creation.

3. Reflective Concepts:
   - Secure routing using decorators (@login_required, @user_passes_test).
   - Custom User model overriding AbstractUser to incorporate User Roles (Admin vs Regular) and profile elements.
   - Secure and scalable Relational Database Architecture via ForeignKey and ManyToManyField.

Steps Completed:
- Initialized Django Project.
- Configured settings.py for Static, Media, Auth parameters.
- Built abstract 'accounts' app implementing Role-Based schemas.
- Built 'tasks' app creating Task, Team, and Comment models.
- Set up beautiful UI integrating interactive Bootstrap forms.
- Deployed Admin Panel for analytical insights into team productivity.

This project is visually rich and designed specifically for maximizing team convenience.
"""

pdf.multi_cell(w=0, h=8, txt=content)
pdf.ln(10)
pdf.set_font('helvetica', 'I', 10)
pdf.cell(w=0, h=10, txt=f'Report generated on: {datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")}')

pdf.output('TaskBuddy_Project_Documentation.pdf')
print("PDF Generated Successfully!")
