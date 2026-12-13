# Nathan Jennings
# CIS261
# WK10 VIBE Coding

"""Manage student test scores and calculate final grades."""

from pathlib import Path


DATA_FILE = Path("student_grades.txt")


class Student:
    """A student's test scores and calculated grade."""

    def __init__(self, name, student_id, test_scores):
        self.name = name
        self.id = student_id
        self.test_scores = test_scores
        self.average = sum(test_scores) / len(test_scores)
        self.grade = self.calculate_grade(self.average)

    @staticmethod
    def calculate_grade(average):
        if average >= 90:
            return "A"
        if average >= 80:
            return "B"
        if average >= 70:
            return "C"
        if average >= 60:
            return "D"
        return "F"


def load_students():
    """Load valid student records; report malformed records and file errors."""
    students = []
    try:
        with DATA_FILE.open("r", encoding="utf-8") as file:
            for line_number, line in enumerate(file, start=1):
                fields = line.rstrip("\n").split("|")
                try:
                    if len(fields) != 7:
                        raise ValueError("expected 7 pipe-delimited fields")
                    name, student_id = fields[0], fields[1]
                    scores = [float(value) for value in fields[2:5]]
                    if not name or not student_id:
                        raise ValueError("name and ID cannot be empty")
                    if any(not 0 <= score <= 100 for score in scores):
                        raise ValueError("test scores must be between 0 and 100")
                    students.append(Student(name, student_id, scores))
                except ValueError as error:
                    print(f"Skipping invalid record on line {line_number}: {error}.")
    except FileNotFoundError:
        print("No saved student records found. Starting with an empty class.")
    except OSError as error:
        print(f"Could not load student records: {error}")
    return students


def save_students(students):
    """Write all student records to the data file."""
    try:
        with DATA_FILE.open("w", encoding="utf-8") as file:
            for student in students:
                scores = "|".join(f"{score:.2f}" for score in student.test_scores)
                file.write(
                    f"{student.name}|{student.id}|{scores}|"
                    f"{student.average:.2f}|{student.grade}\n"
                )
    except OSError as error:
        print(f"Could not save student records: {error}")
        return False
    return True


def prompt_text(prompt):
    """Read text, returning None when the user requests cancellation."""
    value = input(prompt).strip()
    if value.upper() == "ESC" or value == "\x1b":
        return None
    return value


def add_student(students):
    """Prompt for one student and append a validated record."""
    print("\nAdd Student (type ESC at any prompt to cancel)")
    name = prompt_text("Student name: ")
    if name is None:
        print("Student entry cancelled.")
        return
    student_id = prompt_text("Student ID: ")
    if student_id is None:
        print("Student entry cancelled.")
        return
    if not name or not student_id or "|" in name or "|" in student_id:
        print("Name and ID must be non-empty and cannot contain '|'.")
        return

    scores = []
    for test_number in range(1, 4):
        while True:
            value = prompt_text(f"Test {test_number} score (0-100): ")
            if value is None:
                print("Student entry cancelled.")
                return
            try:
                score = float(value)
                if 0 <= score <= 100:
                    scores.append(score)
                    break
                print("Enter a score between 0 and 100.")
            except ValueError:
                print("Enter a valid number.")

    student = Student(name, student_id, scores)
    students.append(student)
    print(f"Added {student.name}: average {student.average:.2f}, grade {student.grade}.")
    save_students(students)


def display_students(students):
    """Display every student in a formatted table."""
    if not students:
        print("\nNo student records to display.")
        return

    headers = ("Name", "Student ID", "Test 1", "Test 2", "Test 3", "Average", "Grade")
    rows = [
        (
            student.name,
            student.id,
            *(f"{score:.2f}" for score in student.test_scores),
            f"{student.average:.2f}",
            student.grade,
        )
        for student in students
    ]
    widths = [
        max(len(headers[index]), *(len(row[index]) for row in rows))
        for index in range(len(headers))
    ]
    format_row = " | ".join(f"{{:<{width}}}" for width in widths)
    print("\n" + format_row.format(*headers))
    print("-+-".join("-" * width for width in widths))
    for row in rows:
        print(format_row.format(*row))


def display_statistics(students):
    """Display the highest, lowest, and overall class average."""
    if not students:
        print("\nNo student records available for statistics.")
        return

    averages = [student.average for student in students]
    print(f"\nHighest average: {max(averages):.2f}")
    print(f"Lowest average:  {min(averages):.2f}")
    print(f"Class average:   {sum(averages) / len(averages):.2f}")


def search_student(students):
    """Find and display students by case-insensitive exact name."""
    name = prompt_text("\nEnter the student's name to search for: ")
    if name is None:
        print("Search cancelled.")
        return
    matches = [student for student in students if student.name.casefold() == name.casefold()]
    if matches:
        display_students(matches)
    else:
        print(f"No student found with the name '{name}'.")


def main():
    students = load_students()
    while True:
        print(
            "\nStudent Grade Calculator\n"
            "1. Add student\n"
            "2. Display all students\n"
            "3. Display class statistics\n"
            "4. Search by name\n"
            "ESC. Save and exit"
        )
        choice = input("Choose an option: ").strip()
        if choice.upper() == "ESC" or choice == "\x1b":
            save_students(students)
            print("Student records saved. Goodbye!")
            break
        if choice == "1":
            add_student(students)
        elif choice == "2":
            display_students(students)
        elif choice == "3":
            display_statistics(students)
        elif choice == "4":
            search_student(students)
        else:
            print("Invalid option. Choose 1-4 or press ESC to exit.")


if __name__ == "__main__":
    main()
