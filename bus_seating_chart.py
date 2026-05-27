import json
import os
from typing import List, Optional

class Student:
    """Represents a student with name, grade, and seat assignment."""
    
    def __init__(self, name: str, grade: str, seat: str):
        self.name = name
        self.grade = grade
        self.seat = seat
    
    def __repr__(self):
        return f"{self.name} (Grade {self.grade}) - Seat {self.seat}"
    
    def to_dict(self):
        return {"name": self.name, "grade": self.grade, "seat": self.seat}
    
    @classmethod
    def from_dict(cls, data):
        return cls(data["name"], data["grade"], data["seat"])


class BusSeatingChart:
    """Manages the school bus seating chart."""
    
    DATA_FILE = "seating_data.json"
    MAX_ROWS = 24
    VALID_SEAT_LETTERS = ('a', 'b')
    
    def __init__(self):
        self.students: List[Student] = []
        self.load_from_file()
    
    def add_student(self, name: str, grade: str, seat: str) -> bool:
        """Add a student to the seating chart. Returns True if successful."""
        if not name or not grade or not seat:
            print("Error: All fields (name, grade, seat) are required.")
            return False
        
        if self.seat_exists(seat):
            print(f"Error: Seat {seat} is already occupied. Please choose a different seat.")
            return False
        
        if not self.validate_seat_format(seat):
            print(f"Error: Seat format invalid. Use format like '1a' or '1b' and seat number must be 1-{self.MAX_ROWS}.")
            return False
        
        student = Student(name, grade, seat.lower())
        self.students.append(student)
        print(f"✓ Student '{name}' added to seat {seat.lower()}")
        return True
    
    def seat_exists(self, seat: str) -> bool:
        """Check if a seat is already occupied."""
        return any(student.seat.lower() == seat.lower() for student in self.students)
    
    def validate_seat_format(self, seat: str) -> bool:
        """Validate seat format (e.g., '1a', '2b', '10a')."""
        if len(seat) < 2:
            return False
        seat = seat.lower()
        seat_letter = seat[-1]
        row_text = seat[:-1]
        if seat_letter not in self.VALID_SEAT_LETTERS:
            return False
        try:
            row_num = int(row_text)
            return 1 <= row_num <= self.MAX_ROWS
        except ValueError:
            return False
    
    def view_seating_chart(self):
        """Display the seating chart organized by seat."""
        if not self.students:
            print("No students in the seating chart yet.")
            return

        lines = self.get_seating_chart_lines()
        for line in lines:
            print(line)

    def get_seating_chart_lines(self) -> List[str]:
        """Return the seating chart as a list of printable text lines."""
        rows = {row_num: {} for row_num in range(1, self.MAX_ROWS + 1)}
        for student in self.students:
            row_num = int(student.seat[:-1])
            seat_letter = student.seat[-1].lower()
            rows[row_num][seat_letter] = student

        lines = []
        lines.append("\n" + "="*88)
        lines.append("SCHOOL BUS SEATING CHART")
        lines.append("="*88)
        lines.append("(Girls on left = b, Boys on right = a)")
        lines.append("="*88)

        for row_num in sorted(rows):
            row = rows[row_num]
            left = row.get('b')
            right = row.get('a')

            left_text = f"{left.name} (Grade {left.grade})" if left else "Empty"
            right_text = f"{right.name} (Grade {right.grade})" if right else "Empty"

            lines.append(f"\nRow {row_num:02}: ")
            lines.append(f"  Left  [ {row_num}b ]: {left_text:<36} | Right [ {row_num}a ]: {right_text}")
            lines.append("  " + "-" * 86)

        lines.append("\n" + "="*88)
        lines.append(f"Total Students: {len(self.students)}")
        lines.append("="*88 + "\n")
        return lines

    def export_seating_chart(self, filename: str = "seating_chart.txt") -> bool:
        """Save the seating chart to a text file for printing."""
        try:
            lines = self.get_seating_chart_lines()
            with open(filename, 'w', encoding='utf-8') as f:
                f.write("\n".join(lines))
            print(f"✓ Seating chart exported to {filename}")
            return True
        except Exception as e:
            print(f"Error exporting seating chart: {e}")
            return False

    def print_seating_chart(self, filename: str = "seating_chart.txt") -> bool:
        """Save and send the seating chart to the default printer when possible."""
        if not self.export_seating_chart(filename):
            return False

        if os.name == 'nt':
            try:
                os.startfile(filename, 'print')
                print(f"✓ Sent {filename} to the default printer.")
                return True
            except Exception as e:
                print(f"Error sending file to printer: {e}")
                return False
        else:
            print("Printing is only supported automatically on Windows. Please print the file manually:")
            print(f"  {os.path.abspath(filename)}")
            return True

    def search_student(self, search_term: str) -> List[Student]:
        """Search for students by name, grade, or seat."""
        search_term = search_term.lower()
        results = [
            s for s in self.students
            if search_term in s.name.lower() 
            or search_term in s.grade.lower()
            or search_term in s.seat.lower()
        ]
        return results
    
    def remove_student(self, seat: str) -> bool:
        """Remove a student by seat number."""
        original_length = len(self.students)
        self.students = [s for s in self.students if s.seat.lower() != seat.lower()]
        
        if len(self.students) < original_length:
            print(f"✓ Student in seat {seat} has been removed.")
            return True
        else:
            print(f"Error: No student found in seat {seat}.")
            return False
    
    def save_to_file(self) -> bool:
        """Save the seating chart to a JSON file."""
        try:
            data = [student.to_dict() for student in self.students]
            with open(self.DATA_FILE, 'w') as f:
                json.dump(data, f, indent=2)
            print(f"✓ Seating chart saved to {self.DATA_FILE}")
            return True
        except Exception as e:
            print(f"Error saving to file: {e}")
            return False
    
    def load_from_file(self) -> bool:
        """Load the seating chart from a JSON file."""
        if not os.path.exists(self.DATA_FILE):
            return True  # No file yet, start fresh
        
        try:
            with open(self.DATA_FILE, 'r') as f:
                data = json.load(f)
            self.students = [Student.from_dict(item) for item in data]
            print(f"✓ Seating chart loaded from {self.DATA_FILE} ({len(self.students)} students)")
            return True
        except Exception as e:
            print(f"Error loading from file: {e}")
            return False
    
    def get_students_by_grade(self, grade: str) -> List[Student]:
        """Get all students in a specific grade."""
        return [s for s in self.students if s.grade.lower() == grade.lower()]
    
    def list_all_students(self):
        """Display all students in the chart."""
        if not self.students:
            print("No students in the seating chart yet.")
            return
        
        print("\n" + "="*60)
        print("ALL STUDENTS")
        print("="*60)
        for i, student in enumerate(sorted(self.students, key=lambda s: s.name), 1):
            print(f"{i}. {student}")
        print("="*60 + "\n")


def display_menu():
    """Display the main menu."""
    print("\n" + "="*60)
    print("SCHOOL BUS SEATING CHART MANAGER")
    print("="*60)
    print("1. Add a student")
    print("2. View seating chart")
    print("3. Preview and print seating chart")
    print("4. Export seating chart to file")
    print("5. Search for student")
    print("6. List all students")
    print("7. View students by grade")
    print("8. Remove a student")
    print("9. Save and exit")
    print("="*60)


def main():
    """Main program loop."""
    chart = BusSeatingChart()
    
    print("\nWelcome to the School Bus Seating Chart Manager!")
    
    while True:
        display_menu()
        choice = input("Enter your choice (1-9): ").strip()
        
        if choice == '1':
            print("\n--- Add Student ---")
            name = input("Enter student name: ").strip()
            grade = input("Enter grade (e.g., K, 1, 2, 3...): ").strip()
            seat = input("Enter seat (e.g., 1a for Row 1 Male, 1b for Row 1 Female): ").strip()
            chart.add_student(name, grade, seat)
        
        elif choice == '2':
            chart.view_seating_chart()
        
        elif choice == '3':
            print("\n--- Preview and Print Seating Chart ---")
            chart.view_seating_chart()
            confirm = input("Print this seating chart? (y/n): ").strip().lower()
            if confirm == 'y':
                filename = input("Enter print filename [seating_chart.txt]: ").strip() or "seating_chart.txt"
                chart.print_seating_chart(filename)
            else:
                print("Print canceled.")
        
        elif choice == '4':
            print("\n--- Export Seating Chart ---")
            filename = input("Enter export filename [seating_chart.txt]: ").strip() or "seating_chart.txt"
            chart.export_seating_chart(filename)
        
        elif choice == '5':
            print("\n--- Search Student ---")
            search_term = input("Enter name, grade, or seat to search: ").strip()
            results = chart.search_student(search_term)
            if results:
                print(f"\nFound {len(results)} result(s):")
                for result in results:
                    print(f"  - {result}")
            else:
                print(f"No students found matching '{search_term}'")
        
        elif choice == '6':
            chart.list_all_students()
        
        elif choice == '7':
            print("\n--- Students by Grade ---")
            grade = input("Enter grade to view: ").strip()
            students = chart.get_students_by_grade(grade)
            if students:
                print(f"\nGrade {grade} has {len(students)} student(s):")
                for student in students:
                    print(f"  - {student}")
            else:
                print(f"No students found in grade {grade}")
        
        elif choice == '8':
            print("\n--- Remove Student ---")
            seat = input("Enter seat number to remove (e.g., 1a): ").strip()
            chart.remove_student(seat)
        
        elif choice == '9':
            chart.save_to_file()
            print("\nGoodbye!")
            break
        
        else:
            print("Invalid choice. Please enter a number between 1 and 9.")


if __name__ == "__main__":
    main()
