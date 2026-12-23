"""
SmartCampus - Student Attendance & Academic Performance Management System
A simplified, menu-driven Python application designed for Python IDLE.

Data files (created automatically in the same folder as this script):
  - students.csv           : Student details
  - attendance.json        : Daily attendance records
  - results.csv            : Examination marks
  - smartcampus_report.txt : Generated summary report
"""

import csv
import json
import os
from datetime import datetime

# ---------------------------------------------------------------------------
# Configuration & File Paths
# ---------------------------------------------------------------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STUDENTS_FILE = os.path.join(BASE_DIR, "students.csv")
ATTENDANCE_FILE = os.path.join(BASE_DIR, "attendance.json")
RESULTS_FILE = os.path.join(BASE_DIR, "results.csv")
REPORT_FILE = os.path.join(BASE_DIR, "smartcampus_report.txt")

ATTENDANCE_THRESHOLD = 75.0   # Minimum required attendance percentage
PASS_MARK = 40.0              # Minimum marks to pass a subject (out of 100)
LOW_PERF_THRESHOLD = 50.0     # Average mark threshold for low performance

# In-memory data stores
students = {}    # {student_id: {"name", "department", "year", "contact"}}
attendance = {}  # {student_id: {"YYYY-MM-DD": "Present" | "Absent"}}
results = []     # [{"student_id", "subject", "marks"}, ...]


# ---------------------------------------------------------------------------
# Data Loading & Saving (CSV / JSON)
# ---------------------------------------------------------------------------
def load_students():
    students.clear()
    if not os.path.exists(STUDENTS_FILE):
        return
    with open(STUDENTS_FILE, "r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        for row in reader:
            sid = row["student_id"].strip().upper()
            students[sid] = {
                "name": row["name"].strip(),
                "department": row["department"].strip().upper(),
                "year": row["year"].strip(),
                "contact": row["contact"].strip(),
            }


def save_students():
    with open(STUDENTS_FILE, "w", newline="", encoding="utf-8") as file:
        fieldnames = ["student_id", "name", "department", "year", "contact"]
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        for sid in sorted(students):
            info = students[sid]
            writer.writerow({
                "student_id": sid,
                "name": info["name"],
                "department": info["department"],
                "year": info["year"],
                "contact": info["contact"],
            })


def load_attendance():
    attendance.clear()
    if not os.path.exists(ATTENDANCE_FILE):
        return
    try:
        with open(ATTENDANCE_FILE, "r", encoding="utf-8") as file:
            data = json.load(file)
            if isinstance(data, dict):
                attendance.update(data)
    except json.JSONDecodeError:
        print("Warning: attendance.json is empty or corrupted. Starting fresh.")


def save_attendance():
    with open(ATTENDANCE_FILE, "w", encoding="utf-8") as file:
        json.dump(attendance, file, indent=4, sort_keys=True)


def load_results():
    results.clear()
    if not os.path.exists(RESULTS_FILE):
        return
    with open(RESULTS_FILE, "r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        for row in reader:
            results.append({
                "student_id": row["student_id"].strip().upper(),
                "subject": row["subject"].strip().title(),
                "marks": float(row["marks"]),
            })


def save_results():
    with open(RESULTS_FILE, "w", newline="", encoding="utf-8") as file:
        fieldnames = ["student_id", "subject", "marks"]
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        for record in results:
            writer.writerow(record)


def load_all_data():
    load_students()
    load_attendance()
    load_results()


# ---------------------------------------------------------------------------
# Helper Functions
# ---------------------------------------------------------------------------
def prompt_non_empty(message):
    while True:
        value = input(message).strip()
        if value:
            return value
        print("Input cannot be empty. Please try again.")


def prompt_year(default=None):
    prompt = f"Enter Year (1-4) [{default}]: " if default else "Enter Year (1-4): "
    while True:
        value = input(prompt).strip()
        if not value and default:
            return default
        if value in ("1", "2", "3", "4"):
            return value
        print("Invalid year. Please enter 1, 2, 3, or 4.")


def prompt_contact(default=None):
    prompt = f"Enter Contact Number [{default}]: " if default else "Enter Contact Number: "
    while True:
        value = input(prompt).strip()
        if not value and default:
            return default
        if value.isdigit() and 7 <= len(value) <= 15:
            return value
        print("Invalid contact number. Enter 7 to 15 digits only.")


def prompt_date():
    today = datetime.now().strftime("%Y-%m-%d")
    while True:
        date_str = input(f"Enter Date (YYYY-MM-DD) [Press Enter for {today}]: ").strip()
        if not date_str:
            return today
        try:
            datetime.strptime(date_str, "%Y-%m-%d")
            return date_str
        except ValueError:
            print("Invalid date format. Please use YYYY-MM-DD.")


def prompt_status(prompt_text):
    while True:
        raw = input(prompt_text).strip().lower()
        if raw in ("p", "present"):
            return "Present"
        if raw in ("a", "absent"):
            return "Absent"
        print("Invalid status. Enter P (Present) or A (Absent).")


def get_attendance_stats(sid):
    """Return (present_count, total_days, percentage) for a student."""
    records = attendance.get(sid, {})
    total = len(records)
    if total == 0:
        return 0, 0, None
    present = sum(1 for status in records.values() if status == "Present")
    percentage = (present / total) * 100
    return present, total, percentage


def get_student_results(sid):
    return [r for r in results if r["student_id"] == sid]


def get_student_average(sid):
    student_marks = [r["marks"] for r in results if r["student_id"] == sid]
    if not student_marks:
        return None
    return sum(student_marks) / len(student_marks)


def get_failed_subjects(sid):
    return [(r["subject"], r["marks"]) for r in results if r["student_id"] == sid and r["marks"] < PASS_MARK]


def print_student_table(student_ids):
    if not student_ids:
        print("No students found.")
        return
    print("-" * 74)
    print(f"{'ID':<10} {'Name':<22} {'Dept':<10} {'Year':<6} {'Contact':<16}")
    print("-" * 74)
    for sid in student_ids:
        s = students[sid]
        print(f"{sid:<10} {s['name']:<22} {s['department']:<10} {s['year']:<6} {s['contact']:<16}")
    print("-" * 74)


# ---------------------------------------------------------------------------
# A. Student Management
# ---------------------------------------------------------------------------
def add_student():
    print("\n--- Add New Student ---")
    sid = prompt_non_empty("Enter Student ID (e.g., S107): ").upper()
    if sid in students:
        print(f"Error: Student ID '{sid}' already exists.")
        return
    name = prompt_non_empty("Enter Full Name: ")
    department = prompt_non_empty("Enter Department (e.g., CSE, ECE, ME): ").upper()
    year = prompt_year()
    contact = prompt_contact()

    students[sid] = {
        "name": name,
        "department": department,
        "year": year,
        "contact": contact,
    }
    save_students()
    print(f"Student '{name}' ({sid}) added successfully.")


def display_all_students():
    print("\n--- All Registered Students ---")
    print_student_table(sorted(students))


def search_student():
    print("\n--- Search Student ---")
    query = prompt_non_empty("Enter Student ID or Name to search: ").lower()
    matches = [
        sid for sid in sorted(students)
        if query in sid.lower() or query in students[sid]["name"].lower()
    ]
    if matches:
        print(f"\nFound {len(matches)} matching student(s):")
        print_student_table(matches)
    else:
        print("No matching student found.")


def update_student():
    print("\n--- Update Student Details ---")
    sid = prompt_non_empty("Enter Student ID to update: ").upper()
    if sid not in students:
        print(f"Student ID '{sid}' not found.")
        return

    current = students[sid]
    print("Press Enter to keep the existing value.")
    new_name = input(f"Enter Name [{current['name']}]: ").strip() or current["name"]
    new_dept = (input(f"Enter Department [{current['department']}]: ").strip() or current["department"]).upper()
    new_year = prompt_year(default=current["year"])
    new_contact = prompt_contact(default=current["contact"])

    students[sid] = {
        "name": new_name,
        "department": new_dept,
        "year": new_year,
        "contact": new_contact,
    }
    save_students()
    print(f"Student '{sid}' updated successfully.")


def delete_student():
    print("\n--- Delete Student Record ---")
    sid = prompt_non_empty("Enter Student ID to delete: ").upper()
    if sid not in students:
        print(f"Student ID '{sid}' not found.")
        return

    confirm = input(f"Delete '{students[sid]['name']}' ({sid}) and related records? (y/n): ").strip().lower()
    if confirm != "y":
        print("Deletion cancelled.")
        return

    del students[sid]
    attendance.pop(sid, None)
    results[:] = [r for r in results if r["student_id"] != sid]

    save_students()
    save_attendance()
    save_results()
    print(f"Student '{sid}' and related records deleted.")


def display_department_wise_students():
    print("\n--- Department-wise Student Details ---")
    if not students:
        print("No students registered.")
        return

    departments = {}
    for sid, info in sorted(students.items()):
        dept = info["department"]
        departments.setdefault(dept, []).append(sid)

    for dept in sorted(departments):
        print(f"\nDepartment: {dept} ({len(departments[dept])} student(s))")
        print_student_table(departments[dept])


def student_menu():
    while True:
        print("\n========== STUDENT MANAGEMENT ==========")
        print("1. Add New Student")
        print("2. Display All Students")
        print("3. Search Student (ID or Name)")
        print("4. Update Student Details")
        print("5. Delete Student Record")
        print("6. Display Department-wise Students")
        print("0. Back to Main Menu")
        choice = input("Enter choice: ").strip()

        if choice == "1":
            add_student()
        elif choice == "2":
            display_all_students()
        elif choice == "3":
            search_student()
        elif choice == "4":
            update_student()
        elif choice == "5":
            delete_student()
        elif choice == "6":
            display_department_wise_students()
        elif choice == "0":
            break
        else:
            print("Invalid choice. Please try again.")


# ---------------------------------------------------------------------------
# B. Attendance Management
# ---------------------------------------------------------------------------
def record_attendance():
    print("\n--- Record Daily Attendance ---")
    if not students:
        print("No students registered. Add students first.")
        return

    print("1. Record for a single student")
    print("2. Record for all students")
    mode = input("Enter choice: ").strip()
    if mode not in ("1", "2"):
        print("Invalid choice.")
        return

    date_str = prompt_date()
    if mode == "1":
        target_ids = [prompt_non_empty("Enter Student ID: ").upper()]
        if target_ids[0] not in students:
            print(f"Student ID '{target_ids[0]}' not found.")
            return
    else:
        target_ids = sorted(students)

    updated = False
    for sid in target_ids:
        attendance.setdefault(sid, {})
        # Prevent duplicate entry for the same student on the same date
        if date_str in attendance[sid]:
            print(f"Skipping {sid} ({students[sid]['name']}): already marked '{attendance[sid][date_str]}' on {date_str}.")
            continue
        status = prompt_status(f"  {sid} - {students[sid]['name']} [P/A]: ")
        attendance[sid][date_str] = status
        updated = True

    if updated:
        save_attendance()
        print("Attendance saved successfully.")
    else:
        print("No new attendance records were added.")


def view_attendance_history():
    print("\n--- Student Attendance History ---")
    sid = prompt_non_empty("Enter Student ID: ").upper()
    if sid not in students:
        print(f"Student ID '{sid}' not found.")
        return

    print(f"\nStudent: {students[sid]['name']} ({sid}) | Dept: {students[sid]['department']}")
    records = attendance.get(sid, {})
    if not records:
        print("No attendance records found.")
        return

    print("-" * 30)
    print(f"{'Date':<15} {'Status':<10}")
    print("-" * 30)
    for date_str in sorted(records):
        print(f"{date_str:<15} {records[date_str]:<10}")
    print("-" * 30)

    present, total, pct = get_attendance_stats(sid)
    print(f"Summary: {present}/{total} Present | Attendance: {pct:.2f}%")
    if pct < ATTENDANCE_THRESHOLD:
        print(f"Status : LOW ATTENDANCE (below {ATTENDANCE_THRESHOLD:.0f}%)")
    else:
        print("Status : Satisfactory")


def view_low_attendance_students():
    print(f"\n--- Students Below {ATTENDANCE_THRESHOLD:.0f}% Attendance ---")
    low_list = []
    for sid in sorted(students):
        present, total, pct = get_attendance_stats(sid)
        if pct is not None and pct < ATTENDANCE_THRESHOLD:
            low_list.append((sid, students[sid]["name"], students[sid]["department"], present, total, pct))

    if not low_list:
        print(f"No students have attendance below {ATTENDANCE_THRESHOLD:.0f}%.")
        return

    print("-" * 70)
    print(f"{'ID':<10} {'Name':<22} {'Dept':<8} {'Present/Total':<15} {'Percent':<10}")
    print("-" * 70)
    for sid, name, dept, present, total, pct in low_list:
        print(f"{sid:<10} {name:<22} {dept:<8} {f'{present}/{total}':<15} {pct:.2f}%")
    print("-" * 70)


def attendance_menu():
    while True:
        print("\n========= ATTENDANCE MANAGEMENT =========")
        print("1. Record Daily Attendance")
        print("2. View Student Attendance History & %")
        print(f"3. Identify Students Below {ATTENDANCE_THRESHOLD:.0f}%")
        print("0. Back to Main Menu")
        choice = input("Enter choice: ").strip()

        if choice == "1":
            record_attendance()
        elif choice == "2":
            view_attendance_history()
        elif choice == "3":
            view_low_attendance_students()
        elif choice == "0":
            break
        else:
            print("Invalid choice. Please try again.")


# ---------------------------------------------------------------------------
# C. Academic Performance & Analytics
# ---------------------------------------------------------------------------
def add_or_update_marks():
    print("\n--- Add / Update Examination Marks ---")
    sid = prompt_non_empty("Enter Student ID: ").upper()
    if sid not in students:
        print(f"Student ID '{sid}' not found.")
        return

    subject = prompt_non_empty("Enter Subject Name: ").title()
    while True:
        try:
            marks = float(input("Enter Marks (0-100): ").strip())
            if 0 <= marks <= 100:
                break
            print("Marks must be between 0 and 100.")
        except ValueError:
            print("Invalid number. Please enter numeric marks.")

    for record in results:
        if record["student_id"] == sid and record["subject"] == subject:
            record["marks"] = marks
            save_results()
            print(f"Updated {subject} marks for {sid} to {marks:.1f}.")
            return

    results.append({"student_id": sid, "subject": subject, "marks": marks})
    save_results()
    print(f"Added {subject} marks ({marks:.1f}) for {sid}.")


def get_ranked_students():
    """Return list of (sid, name, dept, avg_marks) sorted descending by average."""
    ranked = []
    for sid, info in students.items():
        avg = get_student_average(sid)
        if avg is not None:
            ranked.append((sid, info["name"], info["department"], avg))
    ranked.sort(key=lambda item: item[3], reverse=True)
    return ranked


def display_top_3_students():
    print("\n--- Top 3 Students (Academic Performance) ---")
    ranked = get_ranked_students()
    if not ranked:
        print("No examination results found.")
        return

    print("-" * 58)
    print(f"{'Rank':<6} {'ID':<10} {'Name':<22} {'Dept':<8} {'Avg Marks':<10}")
    print("-" * 58)
    for rank, (sid, name, dept, avg) in enumerate(ranked[:3], start=1):
        print(f"{rank:<6} {sid:<10} {name:<22} {dept:<8} {avg:.2f}%")
    print("-" * 58)


def display_class_average():
    print("\n--- Class Average ---")
    if not results:
        print("No examination results found.")
        return

    all_marks = [r["marks"] for r in results]
    overall_avg = sum(all_marks) / len(all_marks)
    ranked = get_ranked_students()
    student_avg_mean = sum(item[3] for item in ranked) / len(ranked)

    print(f"Total Exam Entries         : {len(all_marks)}")
    print(f"Students Evaluated         : {len(ranked)}")
    print(f"Overall Marks Average      : {overall_avg:.2f}")
    print(f"Mean of Student Averages   : {student_avg_mean:.2f}")


def display_failed_students():
    print(f"\n--- Students Who Failed in Subjects (Pass Mark: {PASS_MARK:.0f}) ---")
    found = False
    for sid in sorted(students):
        failed = get_failed_subjects(sid)
        if failed:
            found = True
            subjects_str = ", ".join(f"{subj} ({marks:.1f})" for subj, marks in failed)
            print(f"{sid} - {students[sid]['name']} ({students[sid]['department']}): {subjects_str}")
    if not found:
        print("No students have failed in any subject.")


def display_subject_wise_performance():
    print("\n--- Subject-wise Performance ---")
    if not results:
        print("No examination results found.")
        return

    subject_marks = {}
    for r in results:
        subject_marks.setdefault(r["subject"], []).append(r["marks"])

    print("-" * 68)
    print(f"{'Subject':<16} {'Students':<10} {'Average':<10} {'Highest':<10} {'Lowest':<10} {'Failed':<8}")
    print("-" * 68)
    for subject in sorted(subject_marks):
        marks_list = subject_marks[subject]
        avg = sum(marks_list) / len(marks_list)
        highest = max(marks_list)
        lowest = min(marks_list)
        failed_count = sum(1 for m in marks_list if m < PASS_MARK)
        print(f"{subject:<16} {len(marks_list):<10} {avg:<10.2f} {highest:<10.1f} {lowest:<10.1f} {failed_count:<8}")
    print("-" * 68)


def display_at_risk_students():
    print("\n--- Low Attendance & Low Academic Performance ---")
    print(f"(Criteria: Attendance < {ATTENDANCE_THRESHOLD:.0f}% AND Average < {LOW_PERF_THRESHOLD:.0f} or Failed Subject)")
    at_risk = []
    for sid in sorted(students):
        _, _, att_pct = get_attendance_stats(sid)
        avg = get_student_average(sid)
        failed = get_failed_subjects(sid)

        low_att = att_pct is not None and att_pct < ATTENDANCE_THRESHOLD
        low_perf = (avg is not None and avg < LOW_PERF_THRESHOLD) or bool(failed)

        if low_att and low_perf:
            at_risk.append((sid, students[sid]["name"], students[sid]["department"], att_pct, avg, len(failed)))

    if not at_risk:
        print("No students currently meet both low attendance and low performance criteria.")
        return

    print("-" * 74)
    print(f"{'ID':<10} {'Name':<22} {'Dept':<8} {'Attendance':<12} {'Avg Marks':<12} {'Fails':<6}")
    print("-" * 74)
    for sid, name, dept, att_pct, avg, fail_count in at_risk:
        att_text = f"{att_pct:.2f}%"
        avg_text = f"{avg:.2f}%" if avg is not None else "N/A"
        print(f"{sid:<10} {name:<22} {dept:<8} {att_text:<12} {avg_text:<12} {fail_count:<6}")
    print("-" * 74)


def display_department_performance_summary():
    print("\n--- Department-wise Performance Summary ---")
    if not students:
        print("No students registered.")
        return

    departments = sorted({info["department"] for info in students.values()})
    print("-" * 74)
    print(f"{'Dept':<10} {'Students':<10} {'Avg Attendance':<18} {'Avg Marks':<15} {'Failed Students':<15}")
    print("-" * 74)
    for dept in departments:
        dept_sids = [sid for sid, info in students.items() if info["department"] == dept]

        att_values = [get_attendance_stats(sid)[2] for sid in dept_sids]
        att_values = [v for v in att_values if v is not None]
        avg_att = f"{sum(att_values) / len(att_values):.2f}%" if att_values else "N/A"

        mark_values = [r["marks"] for r in results if r["student_id"] in dept_sids]
        avg_marks = f"{sum(mark_values) / len(mark_values):.2f}" if mark_values else "N/A"

        failed_students = sum(1 for sid in dept_sids if get_failed_subjects(sid))
        print(f"{dept:<10} {len(dept_sids):<10} {avg_att:<18} {avg_marks:<15} {failed_students:<15}")
    print("-" * 74)


def analytics_menu():
    while True:
        print("\n==== ACADEMIC PERFORMANCE & ANALYTICS ====")
        print("1. Add / Update Examination Marks")
        print("2. Display Top 3 Students")
        print("3. Calculate Class Average")
        print("4. Identify Students Who Failed")
        print("5. Display Subject-wise Performance")
        print("6. Identify Low Attendance & Low Performance")
        print("7. Department-wise Performance Summary")
        print("0. Back to Main Menu")
        choice = input("Enter choice: ").strip()

        if choice == "1":
            add_or_update_marks()
        elif choice == "2":
            display_top_3_students()
        elif choice == "3":
            display_class_average()
        elif choice == "4":
            display_failed_students()
        elif choice == "5":
            display_subject_wise_performance()
        elif choice == "6":
            display_at_risk_students()
        elif choice == "7":
            display_department_performance_summary()
        elif choice == "0":
            break
        else:
            print("Invalid choice. Please try again.")


# ---------------------------------------------------------------------------
# D. Text Report Generation
# ---------------------------------------------------------------------------
def generate_report():
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    total_students = len(students)

    att_percentages = []
    below_threshold = []
    for sid in sorted(students):
        present, total, pct = get_attendance_stats(sid)
        if pct is not None:
            att_percentages.append(pct)
            if pct < ATTENDANCE_THRESHOLD:
                below_threshold.append((sid, students[sid]["name"], students[sid]["department"], pct))

    avg_attendance = sum(att_percentages) / len(att_percentages) if att_percentages else None
    ranked = get_ranked_students()

    lines = [
        "=" * 55,
        "          SMARTCAMPUS SUMMARY REPORT",
        "=" * 55,
        f"Generated On            : {timestamp}",
        f"Total Students          : {total_students}",
        f"Average Attendance      : {f'{avg_attendance:.2f}%' if avg_attendance is not None else 'N/A'}",
    ]

    if results:
        class_avg = sum(r["marks"] for r in results) / len(results)
        lines.append(f"Class Average (Marks)   : {class_avg:.2f}")
    else:
        lines.append("Class Average (Marks)   : N/A")

    lines.append("")
    lines.append("Top Performers (Top 3):")
    lines.append("-" * 55)
    if ranked:
        for rank, (sid, name, dept, avg) in enumerate(ranked[:3], start=1):
            lines.append(f"  {rank}. {sid} - {name} ({dept}) | Average: {avg:.2f}%")
    else:
        lines.append("  No examination records available.")

    lines.append("")
    lines.append(f"Students Below Attendance Threshold ({ATTENDANCE_THRESHOLD:.0f}%):")
    lines.append("-" * 55)
    if below_threshold:
        for sid, name, dept, pct in below_threshold:
            lines.append(f"  - {sid} - {name} ({dept}) | Attendance: {pct:.2f}%")
    else:
        lines.append("  None")

    lines.append("=" * 55)
    report_text = "\n".join(lines) + "\n"

    with open(REPORT_FILE, "w", encoding="utf-8") as file:
        file.write(report_text)

    print("\n" + report_text)
    print(f"Report saved to: {REPORT_FILE}")


# ---------------------------------------------------------------------------
# Main Application Loop
# ---------------------------------------------------------------------------
def main():
    load_all_data()
    print(f"Loaded {len(students)} student(s), {len(attendance)} attendance profile(s), {len(results)} result(s).")

    while True:
        print("\n============================================")
        print("   SmartCampus Management System")
        print("============================================")
        print("1. Student Management")
        print("2. Attendance Management")
        print("3. Academic Performance & Analytics")
        print("4. Generate Text Report")
        print("5. Exit")
        choice = input("Enter choice: ").strip()

        if choice == "1":
            student_menu()
        elif choice == "2":
            attendance_menu()
        elif choice == "3":
            analytics_menu()
        elif choice == "4":
            generate_report()
        elif choice == "5":
            print("Exiting SmartCampus. All changes are saved.")
            break
        else:
            print("Invalid choice. Please enter a number from 1 to 5.")


if __name__ == "__main__":
    main()
