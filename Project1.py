### الكود كامل
import json
from abc import ABC, abstractmethod

# 1. Grading Scale من المطلوب
GRADE_SCALE = [
    (90, "A", 4.000), (85, "A-", 3.666), (80, "B+", 3.333), (75, "B", 3.000),
    (70, "B-", 2.666), (65, "C+", 2.333), (60, "C", 2.000), (56, "C-", 1.666),
    (53, "D+", 1.333), (50, "D", 1.000), (0, "F", 0.000)
]

def get_grade(score):
    for min_score, letter, points in GRADE_SCALE:
        if score >= min_score:
            return letter, points
    return "F", 0.000

# 2. OOP Pillars
class FacultyMember(ABC):
    def __init__(self, name):
        self.__name = name # Encapsulation

    @abstractmethod
    def display_info(self):
        pass

    def get_name(self):
        return self.__name

class Student(FacultyMember): # Inheritance
    def __init__(self, name, student_id, level):
        super().__init__(name)
        self.__student_id = student_id # Encapsulation
        self.__level = level
        self.__courses = {} # {course_name: {"credit": 3, "score": 90, "grade": "A", "points": 4.0}}

    # Polymorphism
    def display_info(self):
        print(f"Student: {self.get_name()} | ID: {self.__student_id} | Level: {self.__level}")

    def get_id(self):
        return self.__student_id

    def add_grade(self, course_name, credit, score):
        letter, points = get_grade(score)
        self.__courses[course_name] = {"credit": credit, "score": score, "grade": letter, "points": points}

    def get_cgpa(self):
        if not self.__courses: return 0.0
        total_points = sum(c["points"] * c["credit"] for c in self.__courses.values())
        total_credits = sum(c["credit"] for c in self.__courses.values())
        return round(total_points / total_credits, 3)

    def get_gpa(self):
        # هنا بنحسب على كل المواد المدخلة كسمستر واحد. ممكن تعدلها لسمسترات
        return self.get_cgpa()

    def get_standing(self):
        cgpa = self.get_cgpa()
        if cgpa >= 2.00: return "Good Standing"
        elif cgpa >= 1.666: return "Academic Warning"
        else: return "Academic Probation"

    def get_transcript(self):
        self.display_info()
        print("Course\t\t\tCredit\tScore\tGrade\tPoints")
        for course, data in self.__courses.items():
            print(f"{course[:20]}\t{data['credit']}\t{data['score']}\t{data['grade']}\t{data['points']}")
        print(f"GPA: {self.get_gpa()} | CGPA: {self.get_cgpa()} | Standing: {self.get_standing()}")

    def to_dict(self):
        return {
            "name": self.get_name(), "id": self.__student_id, "level": self.__level, "courses": self.__courses
        }

    @staticmethod
    def from_dict(data):
        s = Student(data["name"], data["id"], data["level"])
        s._Student__courses = data["courses"] # للتحميل من الملف
        return s

class Advisor(FacultyMember): # Inheritance + Polymorphism
    def __init__(self, name, dept):
        super().__init__(name)
        self.__dept = dept

    def display_info(self):
        print(f"Advisor: {self.get_name()} | Department: {self.__dept}")

# 3. System
class AcademicSystem:
    def __init__(self, program_name):
        self.program_name = program_name
        self.students = {}
        self.courses = {
            # Intelligent Systems - Level 2
            "Probability and Statistics II": 3,
            "Introduction to Databases": 3,
            "Numerical Computations": 3,
            "Smart Systems and Computational Intelligence": 3,
            "Operations Research": 3,
            "Cloud Computing": 3,
            "Machine Learning": 3,
            "Data Mining and Analytics": 3,
            "Pattern Recognition": 3,
            "Neural Networks": 3,
        }
        self.data_file = "students_data.json"
        self.load_data()

    def menu(self):
        while True:
            print(f"\n=== {self.program_name} Academic Record System ===")
            print("1. Add Student")
            print("2. Enroll in Course & Enter Grade")
            print("3. View Transcript")
            print("4. Save Data")
            print("5. Load Data")
            print("6. Exit")
            try:
                choice = int(input("Enter choice: "))
                if choice == 1: self.add_student()
                elif choice == 2: self.enroll_grade()
                elif choice == 3: self.view_transcript()
                elif choice == 4: self.save_data()
                elif choice == 5: self.load_data()
                elif choice == 6: break
                else: print("Invalid choice")
            except ValueError:
                print("Error: Please enter a number")

    def add_student(self):
        try:
            name = input("Enter student name: ")
            sid = input("Enter student ID: ")
            level = int(input("Enter level: "))
            self.students[sid] = Student(name, sid, level)
            print("Student added successfully")
        except Exception as e:
            print(f"Error: {e}")

    def enroll_grade(self):
        sid = input("Enter student ID: ")
        if sid not in self.students:
            print("Student not found")
            return
        print("Available Courses:")
        for i, c in enumerate(self.courses.keys(), 1):
            print(f"{i}. {c}")
        try:
            course_idx = int(input("Choose course number: ")) - 1
            course_name = list(self.courses.keys())[course_idx]
            credit = self.courses[course_name]
            score = float(input("Enter score 0-100: "))
            if not 0 <= score <= 100: raise ValueError
            self.students[sid].add_grade(course_name, credit, score)
            print("Grade added")
        except Exception as e:
            print(f"Error: {e}")

    def view_transcript(self):
        sid = input("Enter student ID: ")
        if sid in self.students:
            self.students[sid].get_transcript()
        else:
            print("Student not found")

    def save_data(self):
        data = {sid: s.to_dict() for sid, s in self.students.items()}
        with open(self.data_file, "w") as f:
            json.dump(data, f, indent=4)
        print("Data saved")

    def load_data(self):
        try:
            with open(self.data_file, "r") as f:
                data = json.load(f)
                self.students = {sid: Student.from_dict(d) for sid, d in data.items()}
            print("Data loaded")
        except FileNotFoundError:
            print("No saved data found")

# 4. Run
if __name__ == "__main__":
    system = AcademicSystem("Intelligent Systems")
    system.menu()