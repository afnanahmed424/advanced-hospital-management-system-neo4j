import csv
import json
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
errors = []
checks = 0


def check(condition, message):
    global checks
    checks += 1
    if not condition:
        errors.append(message)


def load(name):
    with open(DATA / name, newline="", encoding="utf-8") as file:
        return list(csv.DictReader(file))


def ids(rows, field):
    return [row[field] for row in rows]


def valid_date(value):
    try:
        date.fromisoformat(value)
        return True
    except ValueError:
        return False


departments = load("departments.csv")
doctors = load("doctors.csv")
patients = load("patients.csv")
appointments = load("appointments.csv")
diagnoses = load("diagnoses.csv")
medicines = load("medicines.csv")
prescriptions = load("prescriptions.csv")
lab_tests = load("lab_tests.csv")
rooms = load("rooms.csv")
admissions = load("admissions.csv")

check(len(departments) == 10, "departments count is not 10")
check(len(doctors) == 60, "doctors count is not 60")
check(len(patients) == 500, "patients count is not 500")
check(len(appointments) == 2500, "appointments count is not 2500")
check(len(medicines) == 80, "medicines count is not 80")
check(len(prescriptions) >= 3000, "prescriptions should be several thousand")
check(len(lab_tests) >= 1200, "lab tests should be at least 1200")
check(len(rooms) >= 60, "rooms count is too low")
check(len(admissions) >= 250, "admissions count is too low")

tables = [
    (departments, "department_id"), (doctors, "doctor_id"),
    (patients, "patient_id"), (appointments, "appointment_id"),
    (diagnoses, "diagnosis_id"), (medicines, "medicine_id"),
    (prescriptions, "prescription_id"), (lab_tests, "lab_test_id"),
    (rooms, "room_id"), (admissions, "admission_id"),
]
for rows, field in tables:
    values = ids(rows, field)
    check(len(values) == len(set(values)), f"duplicate values in {field}")
    check(all(values), f"empty value in {field}")

department_ids = set(ids(departments, "department_id"))
doctor_ids = set(ids(doctors, "doctor_id"))
patient_ids = set(ids(patients, "patient_id"))
appointment_ids = set(ids(appointments, "appointment_id"))
medicine_ids = set(ids(medicines, "medicine_id"))
room_ids = set(ids(rooms, "room_id"))

check(all(r["department_id"] in department_ids for r in doctors), "doctor has missing department")
check(all(r["patient_id"] in patient_ids for r in appointments), "appointment has missing patient")
check(all(r["doctor_id"] in doctor_ids for r in appointments), "appointment has missing doctor")
check(all(r["department_id"] in department_ids for r in appointments), "appointment has missing department")
check(all(r["appointment_id"] in appointment_ids for r in diagnoses), "diagnosis has missing appointment")
check(all(r["appointment_id"] in appointment_ids for r in prescriptions), "prescription has missing appointment")
check(all(r["medicine_id"] in medicine_ids for r in prescriptions), "prescription has missing medicine")
check(all(r["appointment_id"] in appointment_ids for r in lab_tests), "lab test has missing appointment")
check(all(r["patient_id"] in patient_ids for r in admissions), "admission has missing patient")
check(all(r["room_id"] in room_ids for r in admissions), "admission has missing room")

check(all(r["status"] in {"Completed", "Scheduled", "Cancelled", "No-show"} for r in appointments), "bad appointment status")
check(all(r["status"] in {"Completed", "Pending"} for r in lab_tests), "bad lab test status")
check(all(r["status"] in {"Admitted", "Discharged"} for r in admissions), "bad admission status")
check(all(valid_date(r["visit_date"]) for r in appointments), "bad appointment date")
check(all(valid_date(r["registered_on"]) for r in patients), "bad patient registration date")
check(all(valid_date(r["ordered_on"]) for r in lab_tests), "bad lab test date")
check(all(1 <= int(r["age"]) <= 100 for r in patients), "patient age out of range")
check(all(int(r["duration_days"]) > 0 for r in prescriptions), "bad prescription duration")

summary = json.loads((DATA / "summary.json").read_text(encoding="utf-8"))
check(summary["patients"] == len(patients), "summary patient count mismatch")
check(summary["appointments"] == len(appointments), "summary appointment count mismatch")
check(summary["prescriptions"] == len(prescriptions), "summary prescription count mismatch")
check(summary["lab_tests"] == len(lab_tests), "summary lab test count mismatch")

demo_text = (ROOT / "app" / "data.js").read_text(encoding="utf-8")
check(demo_text.startswith("window.HOSPITAL_DATA = "), "demo data file has wrong format")
demo = json.loads(demo_text.removeprefix("window.HOSPITAL_DATA = ").rstrip().rstrip(";"))
check(demo["summary"] == summary, "demo summary does not match data summary")
check(len(demo["doctors"]) == 60, "demo doctor list incomplete")
check(len(demo["recent_appointments"]) > 0, "demo appointments empty")

constraints = (ROOT / "cypher" / "01_constraints.cypher").read_text(encoding="utf-8")
load_cypher = (ROOT / "cypher" / "02_load_data.cypher").read_text(encoding="utf-8")
queries = (ROOT / "cypher" / "03_queries.cypher").read_text(encoding="utf-8")
for label in ["Department", "Doctor", "Patient", "Appointment", "Diagnosis", "Medicine", "Prescription", "LabTest", "Room", "Admission"]:
    check(f":{label}" in constraints, f"missing constraint for {label}")
    check(f":{label}" in load_cypher, f"missing load step for {label}")
check(load_cypher.count("LOAD CSV WITH HEADERS") == 10, "load file should load 10 CSV files")
check(load_cypher.count("MERGE") >= 25, "load file should use MERGE for nodes and relationships")
for text in ["$patient_id", "$doctor_id", "$medicine_id", "Pending", "WORKS_IN", "HAS_APPOINTMENT", "OF_MEDICINE"]:
    check(text in queries or text in load_cypher, f"missing Cypher section: {text}")

# Deeper consistency checks
from collections import Counter, defaultdict
from datetime import timedelta

appt_by_id = {r["appointment_id"]: r for r in appointments}
patient_by_id = {r["patient_id"]: r for r in patients}
doctor_by_id = {r["doctor_id"]: r for r in doctors}
room_by_id = {r["room_id"]: r for r in rooms}
cutoff = date(2025, 12, 10)

expected_headers = {
    "departments.csv": ["department_id", "name", "floor", "description"],
    "doctors.csv": ["doctor_id", "name", "gender", "department_id", "specialization", "experience_years", "consultation_fee", "available_days"],
    "patients.csv": ["patient_id", "name", "gender", "age", "blood_group", "city", "patient_type", "registered_on"],
    "appointments.csv": ["appointment_id", "patient_id", "doctor_id", "department_id", "visit_date", "visit_type", "status", "fee_paid"],
    "diagnoses.csv": ["diagnosis_id", "appointment_id", "patient_id", "doctor_id", "condition", "severity", "diagnosed_on"],
    "medicines.csv": ["medicine_id", "name", "category", "form", "stock", "unit_price"],
    "prescriptions.csv": ["prescription_id", "appointment_id", "patient_id", "doctor_id", "medicine_id", "dosage", "frequency", "duration_days", "prescribed_on"],
    "lab_tests.csv": ["lab_test_id", "appointment_id", "patient_id", "doctor_id", "test_name", "status", "ordered_on", "result_value"],
    "rooms.csv": ["room_id", "room_number", "ward", "floor", "beds", "room_type"],
    "admissions.csv": ["admission_id", "patient_id", "room_id", "admitted_on", "discharged_on", "status", "reason"],
}
for name, headers in expected_headers.items():
    with open(DATA / name, newline="", encoding="utf-8") as file:
        check(next(csv.reader(file)) == headers, f"wrong headers in {name}")

for rows in [departments, doctors, patients, appointments, diagnoses, medicines, prescriptions, lab_tests, rooms, admissions]:
    check(all(value != "" for row in rows for key, value in row.items() if key not in {"result_value", "discharged_on"}), "unexpected empty field")

check(all(doctor_by_id[a["doctor_id"]]["department_id"] == a["department_id"] for a in appointments), "appointment department does not match doctor")
check(all(int(a["fee_paid"]) == (int(doctor_by_id[a["doctor_id"]]["consultation_fee"]) if a["status"] == "Completed" else 0) for a in appointments), "appointment fee logic is wrong")
check(all((date.fromisoformat(a["visit_date"]) > cutoff) == (a["status"] == "Scheduled") for a in appointments), "appointment status does not match visit date")
check(all(patient_by_id[a["patient_id"]]["registered_on"] <= a["visit_date"] for a in appointments), "appointment before patient registration")
check(all(patient_by_id[a["patient_id"]]["registered_on"] <= a["admitted_on"] for a in admissions), "admission before patient registration")

completed_ids = {a["appointment_id"] for a in appointments if a["status"] == "Completed"}
check({d["appointment_id"] for d in diagnoses} == completed_ids, "diagnoses do not match completed appointments")
check(len(diagnoses) == len(completed_ids), "diagnosis count does not match completed appointments")
for rows, label in [(diagnoses, "diagnosis"), (prescriptions, "prescription"), (lab_tests, "lab test")]:
    check(all(r["appointment_id"] in completed_ids for r in rows), f"{label} linked to non-completed appointment")
    check(all(appt_by_id[r["appointment_id"]]["patient_id"] == r["patient_id"] for r in rows), f"{label} patient does not match appointment")
    check(all(appt_by_id[r["appointment_id"]]["doctor_id"] == r["doctor_id"] for r in rows), f"{label} doctor does not match appointment")
check(all(d["diagnosed_on"] == appt_by_id[d["appointment_id"]]["visit_date"] for d in diagnoses), "diagnosis date mismatch")
check(all(r["prescribed_on"] == appt_by_id[r["appointment_id"]]["visit_date"] for r in prescriptions), "prescription date mismatch")
check(all(r["ordered_on"] == appt_by_id[r["appointment_id"]]["visit_date"] for r in lab_tests), "lab order date mismatch")
check(all(v == 1 for v in Counter((r["appointment_id"], r["medicine_id"]) for r in prescriptions).values()), "same medicine prescribed twice in one appointment")
check(all(v == 1 for v in Counter((r["appointment_id"], r["test_name"]) for r in lab_tests).values()), "same lab test ordered twice in one appointment")
check(all((r["status"] == "Pending") == (r["result_value"] == "") for r in lab_tests), "lab result does not match status")
check(all(r["severity"] in {"Mild", "Moderate", "Severe"} for r in diagnoses), "bad diagnosis severity")
check(all(r["gender"] in {"Male", "Female"} for r in doctors + patients), "bad gender value")
check(all(int(r["stock"]) >= 0 and int(r["unit_price"]) > 0 for r in medicines), "bad medicine stock or price")
check(all(int(r["beds"]) > 0 for r in rooms), "room has no beds")

room_use = Counter()
patient_stays = defaultdict(list)
admission_dates_ok = True
for r in admissions:
    admitted = date.fromisoformat(r["admitted_on"])
    discharged = date.fromisoformat(r["discharged_on"]) if r["discharged_on"] else None
    if r["status"] == "Admitted":
        admission_dates_ok &= discharged is None and admitted <= cutoff
        end = cutoff
    else:
        admission_dates_ok &= discharged is not None and admitted < discharged <= cutoff
        end = discharged
    patient_stays[r["patient_id"]].append((admitted, end))
    day = admitted
    while day < end:
        room_use[(r["room_id"], day)] += 1
        day += timedelta(days=1)
check(admission_dates_ok, "admission dates do not match status")
check(all(count <= int(room_by_id[room_id]["beds"]) for (room_id, day), count in room_use.items()), "room used over bed capacity")
overlap = False
for stays in patient_stays.values():
    stays.sort()
    overlap |= any(next_start < prev_end for (_, prev_end), (next_start, _) in zip(stays, stays[1:]))
check(not overlap, "patient has overlapping admissions")

expected_summary = {
    "departments": len(departments), "doctors": len(doctors), "patients": len(patients),
    "appointments": len(appointments), "completed_appointments": len(completed_ids),
    "diagnoses": len(diagnoses), "medicines": len(medicines),
    "prescriptions": len(prescriptions), "lab_tests": len(lab_tests),
    "pending_lab_tests": sum(r["status"] == "Pending" for r in lab_tests),
    "rooms": len(rooms), "admissions": len(admissions),
    "currently_admitted": sum(r["status"] == "Admitted" for r in admissions),
}
check(summary == expected_summary, "summary.json does not exactly match CSV data")
check(len(demo["patients"]) == len(patients), "demo patient search does not include every patient")
check([r["patient_id"] for r in demo["patients"]] == ids(patients, "patient_id"), "demo patients do not match CSV patients")
check(len(demo["departments"]) == len(departments), "demo department list incomplete")
check(sum(r["completed_appointments"] for r in demo["departments"]) == len(completed_ids), "demo department workload total mismatch")
check(sum(r["completed_appointments"] for r in demo["doctors"]) == len(completed_ids), "demo doctor workload total mismatch")
check(all(r["visit_date"] <= "2025-12-10" for r in demo["recent_appointments"]), "demo recent appointments include future visits")
check([r["visit_date"] for r in demo["recent_appointments"]] == sorted((r["visit_date"] for r in demo["recent_appointments"]), reverse=True), "demo recent appointments not sorted")
check(all(r["status"] == "Pending" for r in demo["pending_labs"]), "demo pending labs include completed test")
check([r["ordered_on"] for r in demo["pending_labs"]] == sorted(r["ordered_on"] for r in demo["pending_labs"]), "demo pending labs not oldest first")
medicine_counts = Counter(r["medicine_id"] for r in prescriptions)
check(demo["top_medicines"][0]["prescriptions"] == max(medicine_counts.values()), "demo top medicine mismatch")

script = (ROOT / "app" / "script.js").read_text(encoding="utf-8")
check("function esc(" in script and script.count("esc(") >= 20, "frontend does not escape rendered data")
for filename in ["departments.csv", "doctors.csv", "patients.csv", "medicines.csv", "rooms.csv", "appointments.csv", "diagnoses.csv", "prescriptions.csv", "lab_tests.csv", "admissions.csv"]:
    check(f"file:///{filename}" in load_cypher, f"load file missing {filename}")
for rel in ["WORKS_IN", "HAS_APPOINTMENT", "WITH_DOCTOR", "IN_DEPARTMENT", "RESULTED_IN", "DIAGNOSED_WITH", "DIAGNOSED", "HAS_PRESCRIPTION", "PRESCRIBED", "FOR_PATIENT", "OF_MEDICINE", "HAS_LAB_TEST", "ORDERED", "HAS_ADMISSION", "IN_ROOM"]:
    check(f"[:{rel}]" in load_cypher, f"load file missing relationship {rel}")
check(queries.count("// ") >= 12, "query file should contain 12 numbered queries")
for param in ["$patient_id", "$doctor_id", "$medicine_id", "$search_text"]:
    check(param in queries, f"query file missing parameter {param}")


if errors:
    print(f"FAILED: {len(errors)} problem(s) in {checks} checks")
    for error in errors:
        print("-", error)
    raise SystemExit(1)

print(f"All {checks} checks passed.")
print(json.dumps(summary, indent=2))
