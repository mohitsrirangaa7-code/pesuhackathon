# SmartCampus - Student Attendance & Academic Performance Management System
# code3.py: Fixes file path resolution so stored CSV/JSON data is always loaded!

import csv
import json
import os

# Always look for data files in the SAME folder as this script
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STUDENTS_FILE = os.path.join(BASE_DIR, "students.csv")
ATTENDANCE_FILE = os.path.join(BASE_DIR, "attendance.json")
RESULTS_FILE = os.path.join(BASE_DIR, "results.csv")
REPORT_FILE = os.path.join(BASE_DIR, "smartcampus_report.txt")


# ===========================================================================
# PART D: DATA LOADING & SAVING
# ===========================================================================

def load_students():
    students = {}
    try:
        file = open(STUDENTS_FILE, "r", newline="")
        reader = csv.reader(file)
        next(reader, None)  # skip header
        for row in reader:
            if len(row) == 5:
                sid = row[0].strip()
                students[sid] = {
                    "id": sid,
                    "name": row[1].strip(),
                    "department": row[2].strip(),
                    "year": row[3].strip(),
                    "contact": row[4].strip(),
                }
        file.close()
    except FileNotFoundError:
        print("Warning: students.csv not found at", STUDENTS_FILE)
    return students


def save_students(students):
    file = open(STUDENTS_FILE, "w", newline="")
    writer = csv.writer(file)
    writer.writerow(["ID", "Name", "Department", "Year", "Contact"])
    for s in students.values():
        writer.writerow([s["id"], s["name"], s["department"], s["year"], s["contact"]])
    file.close()


def load_attendance():
    try:
        file = open(ATTENDANCE_FILE, "r")
        data = json.load(file)
        file.close()
        return data
    except FileNotFoundError:
        print("Warning: attendance.json not found at", ATTENDANCE_FILE)
        return {}
    except json.JSONDecodeError:
        print("Warning: attendance.json has invalid JSON format.")
        return {}


def save_attendance(attendance):
    file = open(ATTENDANCE_FILE, "w")
    json.dump(attendance, file, indent=4)
    file.close()


def load_results():
    results = []
    try:
        file = open(RESULTS_FILE, "r", newline="")
        reader = csv.reader(file)
        next(reader, None)  # skip header
        for row in reader:
            if len(row) == 3:
                results.append({
                    "id": row[0].strip(),
                    "subject": row[1].strip(),
                    "marks": float(row[2].strip()),
                })
        file.close()
    except FileNotFoundError:
        print("Warning: results.csv not found at", RESULTS_FILE)
    return results


def save_results(results):
    file = open(RESULTS_FILE, "w", newline="")
    writer = csv.writer(file)
    writer.writerow(["ID", "Subject", "Marks"])
    for r in results:
        writer.writerow([r["id"], r["subject"], r["marks"]])
    file.close()


def save_all(students, attendance, results):
    save_students(students)
    save_attendance(attendance)
    save_results(results)


# ===========================================================================
# HELPER FUNCTIONS
# ===========================================================================

def get_attendance_percentage(sid, attendance):
    records = attendance.get(sid, {})
    total = len(records)
    if total == 0:
        return 0, 0, 0.0
    present = 0
    for status in records.values():
        if status == "Present":
            present = present + 1
    pct = (present / total) * 100
    return present, total, pct


def get_student_average(sid, results):
    total = 0
    count = 0
    for r in results:
        if r["id"] == sid:
            total = total + r["marks"]
            count = count + 1
    if count == 0:
        return None
    return total / count


# ===========================================================================
# PART A: STUDENT MANAGEMENT
# ===========================================================================

def add_student(students):
    print("\n--- Add New Student ---")
    sid = input("Enter Student ID: ").strip()
    if sid == "" or sid in students:
        print("Invalid or duplicate Student ID.")
        return
    name = input("Enter Name: ").strip()
    dept = input("Enter Department: ").strip().upper()
    year = input("Enter Year: ").strip()
    contact = input("Enter Contact Number: ").strip()

    students[sid] = {
        "id": sid,
        "name": name,
        "department": dept,
        "year": year,
        "contact": contact,
    }
    save_students(students)
    print("Student added!")


def display_all_students(students):
    print("\n--- All Registered Students ---")
    if len(students) == 0:
        print("No students found.")
        return
    for s in students.values():
        print(s["id"], "|", s["name"], "|", s["department"], "| Year:", s["year"], "|", s["contact"])


def search_student(students):
    print("\n--- Search Student ---")
    query = input("Enter Student ID or Name: ").strip().lower()
    found = False
    for s in students.values():
        if query in s["id"].lower() or query in s["name"].lower():
            print(s["id"], "|", s["name"], "|", s["department"], "| Year:", s["year"], "|", s["contact"])
            found = True
    if not found:
        print("No matching student found.")


def update_student(students):
    print("\n--- Update Student ---")
    sid = input("Enter Student ID to update: ").strip()
    if sid not in students:
        print("Student ID not found.")
        return
    print("Leave blank to keep old value.")
    name = input("New Name: ").strip()
    dept = input("New Department: ").strip().upper()
    year = input("New Year: ").strip()
    contact = input("New Contact: ").strip()

    if name != "":
        students[sid]["name"] = name
    if dept != "":
        students[sid]["department"] = dept
    if year != "":
        students[sid]["year"] = year
    if contact != "":
        students[sid]["contact"] = contact

    save_students(students)
    print("Student updated!")


def delete_student(students, attendance, results):
    print("\n--- Delete Student ---")
    sid = input("Enter Student ID to delete: ").strip()
    if sid not in students:
        print("Student ID not found.")
        return
    del students[sid]
    if sid in attendance:
        del attendance[sid]

    new_results = []
    for r in results:
        if r["id"] != sid:
            new_results.append(r)
    results.clear()
    results.extend(new_results)

    save_all(students, attendance, results)
    print("Student deleted!")


def department_wise_students(students):
    print("\n--- Department-Wise Students ---")
    depts = {}
    for s in students.values():
        d = s["department"]
        if d not in depts:
            depts[d] = []
        depts[d].append(s)
    for d in depts:
        print("\nDepartment:", d)
        for s in depts[d]:
            print(" ", s["id"], "-", s["name"], "(Year", s["year"] + ")")


# ===========================================================================
# PART B: ATTENDANCE MANAGEMENT
# ===========================================================================

def record_attendance(students, attendance):
    print("\n--- Record Daily Attendance ---")
    if len(students) == 0:
        print("No students registered.")
        return
    date = input("Enter Date (YYYY-MM-DD): ").strip()
    if date == "":
        print("Date cannot be empty.")
        return
    sid = input("Enter Student ID (or type ALL): ").strip()
    if sid.upper() == "ALL":
        target_ids = list(students.keys())
    elif sid in students:
        target_ids = [sid]
    else:
        print("Student ID not found.")
        return

    for tid in target_ids:
        if tid not in attendance:
            attendance[tid] = {}
        if date in attendance[tid]:
            print("Already marked for", students[tid]["name"], "on", date)
            continue

        status_in = input(f"Mark {students[tid]['name']} (P for Present / A for Absent): ").strip().upper()
        if status_in == "P":
            status = "Present"
        elif status_in == "A":
            status = "Absent"
        else:
            print("Invalid input, skipping.")
            continue

        attendance[tid][date] = status
        print("Marked", status, "for", students[tid]["name"])

    save_attendance(attendance)


def view_attendance_percentages(students, attendance):
    print("\n--- Attendance Percentages ---")
    for sid in students:
        present, total, pct = get_attendance_percentage(sid, attendance)
        print(sid, "|", students[sid]["name"], "|", present, "/", total, "|", round(pct, 2), "%")


def low_attendance_students(students, attendance):
    print("\n--- Students Below 75% Attendance ---")
    found = False
    for sid in students:
        present, total, pct = get_attendance_percentage(sid, attendance)
        if total > 0 and pct < 75:
            print(sid, "|", students[sid]["name"], "|", round(pct, 2), "%")
            found = True
    if not found:
        print("No students below 75%.")


def attendance_history(students, attendance):
    print("\n--- Student Attendance History ---")
    sid = input("Enter Student ID: ").strip()
    if sid not in students:
        print("Student ID not found.")
        return
    records = attendance.get(sid, {})
    if len(records) == 0:
        print("No attendance records.")
        return
    for date in sorted(records):
        print(" ", date, ":", records[date])


# ===========================================================================
# PART C: ACADEMIC ANALYTICS & EXAM RESULTS
# ===========================================================================

def record_marks(students, results):
    print("\n--- Record Exam Marks ---")
    sid = input("Enter Student ID: ").strip()
    if sid not in students:
        print("Student ID not found.")
        return
    subject = input("Enter Subject: ").strip()
    try:
        marks = float(input("Enter Marks (0-100): ").strip())
    except ValueError:
        print("Please enter a valid number.")
        return
    if marks < 0 or marks > 100:
        print("Marks must be between 0 and 100.")
        return

    for r in results:
        if r["id"] == sid and r["subject"].lower() == subject.lower():
            r["marks"] = marks
            save_results(results)
            print("Marks updated!")
            return

    results.append({"id": sid, "subject": subject, "marks": marks})
    save_results(results)
    print("Marks recorded!")


def top_3_students(students, results):
    print("\n--- Top 3 Students ---")
    averages = []
    for sid in students:
        avg = get_student_average(sid, results)
        if avg is not None:
            averages.append((students[sid]["name"], sid, avg))
    if len(averages) == 0:
        print("No exam records.")
        return
    averages.sort(key=lambda x: x[2], reverse=True)
    for i in range(min(3, len(averages))):
        name, sid, avg = averages[i]
        print(f"#{i + 1}: {name} ({sid}) - Avg: {round(avg, 2)}")


def class_average(results):
    print("\n--- Class Average ---")
    if len(results) == 0:
        print("No exam records.")
        return
    total = 0
    for r in results:
        total = total + r["marks"]
    print("Class Average:", round(total / len(results), 2))


def failed_students(students, results):
    print("\n--- Failed Students (Marks < 40) ---")
    found = False
    for r in results:
        if r["marks"] < 40:
            name = students.get(r["id"], {}).get("name", "Unknown")
            print(r["id"], "|", name, "|", r["subject"], "|", r["marks"])
            found = True
    if not found:
        print("No failed students.")


def subject_wise_performance(results):
    print("\n--- Subject-Wise Performance ---")
    if len(results) == 0:
        print("No exam records.")
        return
    subjects = {}
    for r in results:
        subj = r["subject"]
        if subj not in subjects:
            subjects[subj] = []
        subjects[subj].append(r["marks"])
    for subj in subjects:
        marks_list = subjects[subj]
        avg = sum(marks_list) / len(marks_list)
        print(subj, "| Avg:", round(avg, 2), "| Max:", max(marks_list), "| Min:", min(marks_list))


def low_att_and_low_perf(students, attendance, results):
    print("\n--- Low Attendance (<75%) & Low Performance (<40 Avg) ---")
    found = False
    for sid in students:
        present, total, pct = get_attendance_percentage(sid, attendance)
        avg = get_student_average(sid, results)
        if total > 0 and pct < 75 and avg is not None and avg < 40:
            print(students[sid]["name"], f"({sid}) -> Att: {round(pct, 2)}%, Avg: {round(avg, 2)}")
            found = True
    if not found:
        print("No students found in this category.")


def department_summary(students, attendance, results):
    print("\n--- Department-Wise Performance Summary ---")
    depts = {}
    for sid in students:
        d = students[sid]["department"]
        if d not in depts:
            depts[d] = []
        depts[d].append(sid)
    for d in depts:
        sids = depts[d]
        att_list = []
        for sid in sids:
            present, total, pct = get_attendance_percentage(sid, attendance)
            if total > 0:
                att_list.append(pct)
        marks_list = [r["marks"] for r in results if r["id"] in sids]
        avg_att = sum(att_list) / len(att_list) if len(att_list) > 0 else 0.0
        avg_marks = sum(marks_list) / len(marks_list) if len(marks_list) > 0 else 0.0
        print(f"Dept: {d} | Students: {len(sids)} | Avg Att: {round(avg_att, 2)}% | Avg Marks: {round(avg_marks, 2)}")


def generate_text_report(students, attendance, results):
    print("\n--- Generating Text Report ---")
    total_students = len(students)
    att_sum = 0
    att_count = 0
    low_att_list = []
    for sid in students:
        present, total, pct = get_attendance_percentage(sid, attendance)
        if total > 0:
            att_sum = att_sum + pct
            att_count = att_count + 1
            if pct < 75:
                low_att_list.append((students[sid]["name"], sid, pct))
    avg_att = att_sum / att_count if att_count > 0 else 0.0

    averages = []
    for sid in students:
        avg = get_student_average(sid, results)
        if avg is not None:
            averages.append((students[sid]["name"], sid, avg))
    averages.sort(key=lambda x: x[2], reverse=True)
    top_3 = averages[:3]

    file = open(REPORT_FILE, "w")
    file.write("=== SmartCampus Summary Report ===\n")
    file.write(f"Total Students: {total_students}\n")
    file.write(f"Average Attendance: {round(avg_att, 2)}%\n\n")
    file.write("Top 3 Performers:\n")
    if len(top_3) == 0:
        file.write("  No exam records.\n")
    else:
        for i in range(len(top_3)):
            name, sid, avg = top_3[i]
            file.write(f"  {i + 1}. {name} ({sid}) - {round(avg, 2)}\n")
    file.write("\nStudents Below 75% Attendance:\n")
    if len(low_att_list) == 0:
        file.write("  None.\n")
    else:
        for name, sid, pct in low_att_list:
            file.write(f"  - {name} ({sid}) - {round(pct, 2)}%\n")
    file.close()
    print(f"Report saved to {REPORT_FILE}")


# ===========================================================================
# MAIN MENU
# ===========================================================================

def main():
    students = load_students()
    attendance = load_attendance()
    results = load_results()
    print("SmartCampus Loaded! Students:", len(students), "| Exam Records:", len(results))

    while True:
        print("\n=== SmartCampus Main Menu ===")
        print("1. Add Student               2. Display All Students")
        print("3. Search Student            4. Update Student")
        print("5. Delete Student            6. Department-Wise Students")
        print("7. Record Attendance         8. Attendance Percentages")
        print("9. Low Attendance (<75%)    10. Attendance History")
        print("11. Record Exam Marks       12. Top 3 Students")
        print("13. Class Average           14. Failed Students")
        print("15. Subject Performance     16. Low Att & Low Perf")
        print("17. Dept Summary            18. Generate Text Report")
        print("0. Exit")
        choice = input("Enter choice: ").strip()

        if choice == "1": add_student(students)
        elif choice == "2": display_all_students(students)
        elif choice == "3": search_student(students)
        elif choice == "4": update_student(students)
        elif choice == "5": delete_student(students, attendance, results)
        elif choice == "6": department_wise_students(students)
        elif choice == "7": record_attendance(students, attendance)
        elif choice == "8": view_attendance_percentages(students, attendance)
        elif choice == "9": low_attendance_students(students, attendance)
        elif choice == "10": attendance_history(students, attendance)
        elif choice == "11": record_marks(students, results)
        elif choice == "12": top_3_students(students, results)
        elif choice == "13": class_average(results)
        elif choice == "14": failed_students(students, results)
        elif choice == "15": subject_wise_performance(results)
        elif choice == "16": low_att_and_low_perf(students, attendance, results)
        elif choice == "17": department_summary(students, attendance, results)
        elif choice == "18": generate_text_report(students, attendance, results)
        elif choice == "0":
            save_all(students, attendance, results)
            print("Data saved. Goodbye!")
            break
        else:
            print("Invalid choice.")


if __name__ == "__main__":
    main()
