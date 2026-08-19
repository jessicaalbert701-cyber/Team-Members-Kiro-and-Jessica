from abc import ABC, abstractmethod
import json
import tkinter as tk
from tkinter import messagebox, ttk

# Grading Scale from project requirements
GRADE_SCALE = [
    (90, "A", 4.000),
    (85, "A-", 3.666),
    (80, "B+", 3.333),
    (75, "B", 3.000),
    (70, "B-", 2.666),
    (65, "C+", 2.333),
    (60, "C", 2.000),
    (56, "C-", 1.666),
    (53, "D+", 1.333),
    (50, "D", 1.000),
    (0, "F", 0.000),
]


def get_grade(score):
    for min_score, letter, points in GRADE_SCALE:
        if score >= min_score:
            return letter, points
    return "F", 0.000


# Abstraction
class FacultyMember(ABC):

    def __init__(self, name, id):
        self.name = name
        self.__id = id

    def get_id(self):
        return self.__id

    @abstractmethod
    def display_info(self):
        pass


# Inheritance + Polymorphism + Encapsulation
class Student(FacultyMember):

    def __init__(self, name, student_id, level):
        super().__init__(name, student_id)
        self.__level = level
        self.__grades = {}  # {course: [score, credits, letter, points]}

    def add_grade(self, course, score, credits):
        if not (0 <= score <= 100):
            raise ValueError("يجب أن تكون الدرجة بين 0 و 100.")
        if credits <= 0:
            raise ValueError("يجب أن تكون الساعات المعتمدة أكبر من 0.")
        letter, points = get_grade(score)
        self.__grades[course] = [score, credits, letter, points]

    def get_cgpa(self):
        if not self.__grades:
            return 0.0
        total_points = sum(data[3] * data[1] for data in self.__grades.values())
        total_credits = sum(data[1] for data in self.__grades.values())
        return round(total_points / total_credits, 3) if total_credits > 0 else 0.0

    def get_standing(self):
        cgpa = self.get_cgpa()
        if cgpa >= 2.0:
            return "Good Standing"
        elif cgpa >= 1.5:
            return "Warning"
        else:
            return "Probation"

    def get_transcript_data(self):
        return self.__grades, self.__level

    def display_info(self):
        return f"Student: {self.name} | CGPA: {self.get_cgpa():.3f}"


class Advisor(FacultyMember):

    def __init__(self, name, advisor_id, department):
        super().__init__(name, advisor_id)
        self.__department = department

    def display_info(self):
        return f"Advisor: {self.name} | Dept: {self.__department}"


class AcademicSystem:

    def __init__(self):
        self.students = {}
        self.courses = [
            "Linear Algebra",
            "Programming I",
            "Data Structures and Algorithms",
            "Machine Learning",
            "Deep Learning",
            "Neural Networks",
            "Data Mining and Analytics",
            "Computer Vision",
            "Natural Language Processing",
            "AI Platforms",
        ]
        self.load_data()

    def add_student(self, name, sid, level):
        if sid in self.students:
            return False
        self.students[sid] = Student(name, sid, level)
        self.save_data()
        return True

    def save_data(self):
        data = {}
        for sid, student in self.students.items():
            grades, level = student.get_transcript_data()
            data[sid] = {"name": student.name, "level": level, "grades": grades}
        with open("academic_data.json", "w") as f:
            json.dump(data, f, indent=4)

    def load_data(self):
        try:
            with open("academic_data.json", "r") as f:
                data = json.load(f)
                for sid, s_info in data.items():
                    student = Student(s_info["name"], sid, s_info["level"])
                    for course, g_info in s_info.get("grades", {}).items():
                        student.add_grade(course, g_info[0], g_info[1])
                    self.students[sid] = student
        except (FileNotFoundError, json.JSONDecodeError):
            self.students = {}


# ==========================================
# GUI Implementation (Tkinter)
# ==========================================


class AcademicApp:

    def __init__(self, root, system):
        self.system = system
        self.root = root
        self.root.title("Academic Management System")
        self.root.geometry("650x550")

        # Create Tab Control
        tab_control = ttk.Notebook(root)

        self.tab1 = ttk.Frame(tab_control)
        self.tab2 = ttk.Frame(tab_control)
        self.tab3 = ttk.Frame(tab_control)

        tab_control.add(self.tab1, text="1. Add Student")
        tab_control.add(self.tab2, text="2. Add Grades")
        tab_control.add(self.tab3, text="3. View Transcript")
        tab_control.pack(expand=1, fill="both")

        self.setup_tab1()
        self.setup_tab2()
        self.setup_tab3()
        self.update_student_dropdowns()

    # --- Tab 1: Add Student ---
    def setup_tab1(self):
        ttk.Label(
            self.tab1, text="Add New Student", font=("Arial", 14, "bold")
        ).pack(pady=15)

        frame = ttk.Frame(self.tab1)
        frame.pack(pady=10)

        ttk.Label(frame, text="Name:").grid(row=0, column=0, padx=5, pady=5, sticky="e")
        self.entry_name = ttk.Entry(frame)
        self.entry_name.grid(row=0, column=1, padx=5, pady=5)

        ttk.Label(frame, text="Student ID:").grid(row=1, column=0, padx=5, pady=5, sticky="e")
        self.entry_id = ttk.Entry(frame)
        self.entry_id.grid(row=1, column=1, padx=5, pady=5)

        ttk.Label(frame, text="Academic Level:").grid(row=2, column=0, padx=5, pady=5, sticky="e")
        self.entry_level = ttk.Entry(frame)
        self.entry_level.grid(row=2, column=1, padx=5, pady=5)

        ttk.Button(
            self.tab1, text="Save Student", command=self.add_student_action
        ).pack(pady=15)

    def add_student_action(self):
        name = self.entry_name.get().strip()
        sid = self.entry_id.get().strip()
        level = self.entry_level.get().strip()

        if not name or not sid or not level:
            messagebox.showwarning("Error", "Please fill in all fields.")
            return

        if self.system.add_student(name, sid, level):
            messagebox.showinfo("Success", f"Student '{name}' added successfully!")
            self.entry_name.delete(0, tk.END)
            self.entry_id.delete(0, tk.END)
            self.entry_level.delete(0, tk.END)
            self.update_student_dropdowns()
        else:
            messagebox.showerror("Error", "Student ID already exists.")

    # --- Tab 2: Add Grades ---
    def setup_tab2(self):
        ttk.Label(
            self.tab2, text="Record Course Grade", font=("Arial", 14, "bold")
        ).pack(pady=15)

        frame = ttk.Frame(self.tab2)
        frame.pack(pady=10)

        ttk.Label(frame, text="Select Student:").grid(row=0, column=0, padx=5, pady=5, sticky="e")
        self.combo_students_tab2 = ttk.Combobox(frame, state="readonly", width=25)
        self.combo_students_tab2.grid(row=0, column=1, padx=5, pady=5)

        ttk.Label(frame, text="Select Course:").grid(row=1, column=0, padx=5, pady=5, sticky="e")
        self.combo_courses = ttk.Combobox(
            frame, values=self.system.courses, state="readonly", width=25
        )
        self.combo_courses.grid(row=1, column=1, padx=5, pady=5)

        ttk.Label(frame, text="Score (0-100):").grid(row=2, column=0, padx=5, pady=5, sticky="e")
        self.entry_score = ttk.Entry(frame, width=28)
        self.entry_score.grid(row=2, column=1, padx=5, pady=5)

        ttk.Label(frame, text="Credit Hours:").grid(row=3, column=0, padx=5, pady=5, sticky="e")
        self.entry_credits = ttk.Entry(frame, width=28)
        self.entry_credits.grid(row=3, column=1, padx=5, pady=5)

        ttk.Button(
            self.tab2, text="Add Grade", command=self.add_grade_action
        ).pack(pady=15)

    def add_grade_action(self):
        selected_student = self.combo_students_tab2.get()
        course = self.combo_courses.get()
        score_str = self.entry_score.get().strip()
        credits_str = self.entry_credits.get().strip()

        if not selected_student or not course or not score_str or not credits_str:
            messagebox.showwarning("Error", "All fields are required.")
            return

        try:
            sid = selected_student.split(" - ")[0]
            score = float(score_str)
            credits = float(credits_str)

            student = self.system.students.get(sid)
            if student:
                student.add_grade(course, score, credits)
                self.system.save_data()
                messagebox.showinfo("Success", f"Grade added for {course}.")
                self.entry_score.delete(0, tk.END)
                self.entry_credits.delete(0, tk.END)
        except ValueError as e:
            # إظهار رسالة الخطأ المحددة سواء كانت خطأ تحويل نص لـ float أو خطأ نطاق الدرجات
            msg = str(e) if str(e) and not str(e).startswith("could not convert string to float") else "Please enter valid numeric values."
            messagebox.showerror("Input Error", msg)

    # --- Tab 3: View Transcript ---
    def setup_tab3(self):
        ttk.Label(
            self.tab3, text="View Student Transcript", font=("Arial", 14, "bold")
        ).pack(pady=10)

        frame = ttk.Frame(self.tab3)
        frame.pack(pady=5)

        ttk.Label(frame, text="Select Student:").pack(side=tk.LEFT, padx=5)
        self.combo_students_tab3 = ttk.Combobox(frame, state="readonly", width=25)
        self.combo_students_tab3.pack(side=tk.LEFT, padx=5)

        ttk.Button(
            frame, text="Show Transcript", command=self.show_transcript
        ).pack(side=tk.LEFT, padx=5)

        self.info_label = ttk.Label(
            self.tab3, text="", font=("Arial", 10, "italic")
        )
        self.info_label.pack(pady=5)

        # Treeview to display grades
        columns = ("Course", "Score", "Credits", "Letter", "Points")
        self.tree = ttk.Treeview(self.tab3, columns=columns, show="headings")

        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=100, anchor="center")

        self.tree.pack(expand=True, fill="both", padx=10, pady=10)

    def show_transcript(self):
        selected_student = self.combo_students_tab3.get()
        if not selected_student:
            messagebox.showwarning("Error", "Please select a student.")
            return

        sid = selected_student.split(" - ")[0]
        student = self.system.students.get(sid)

        for item in self.tree.get_children():
            self.tree.delete(item)

        if student:
            grades, level = student.get_transcript_data()
            self.info_label.config(
                text=f"{student.display_info()} | Standing: {student.get_standing()} | Level: {level}"
            )

            for course, data in grades.items():
                # data = [score, credits, letter, points]
                self.tree.insert(
                    "", tk.END, values=(course, data[0], data[1], data[2], data[3])
                )

    def update_student_dropdowns(self):
        student_list = [
            f"{sid} - {s.name}" for sid, s in self.system.students.items()
        ]
        self.combo_students_tab2["values"] = student_list
        self.combo_students_tab3["values"] = student_list


if __name__ == "__main__":
    system = AcademicSystem()
    root = tk.Tk()
    app = AcademicApp(root, system)
    root.mainloop()