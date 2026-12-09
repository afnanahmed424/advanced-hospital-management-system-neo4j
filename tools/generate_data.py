import csv
import json
import random
from collections import Counter
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
APP = ROOT / "app"
rng = random.Random(12)

male_names = ["Ahmed", "Ali", "Hassan", "Usman", "Bilal", "Hamza", "Omar", "Yusuf", "Ibrahim", "Khalid", "Tariq", "Imran", "Shahid", "Naveed", "Asad", "Faisal", "Waqas", "Adnan", "Rizwan", "Sajid"]
female_names = ["Fatima", "Ayesha", "Maryam", "Zainab", "Hira", "Mahnoor", "Iqra", "Noor", "Amna", "Sana", "Rabia", "Shazia", "Nadia", "Farah", "Mehwish", "Anum", "Kiran", "Saima", "Uzma", "Hafsa"]
last_names = ["Khan", "Ahmed", "Malik", "Raza", "Shah", "Iqbal", "Hussain", "Akhtar", "Mehmood", "Aslam", "Yousaf", "Siddiqui", "Chaudhry", "Butt", "Dar", "Mir", "Qureshi", "Abbas", "Gill", "Cheema"]
cities = ["Islamabad", "Rawalpindi", "Lahore", "Karachi", "Peshawar", "Faisalabad", "Multan", "Rawalakot", "Muzaffarabad", "Abbottabad"]
blood_groups = ["A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"]

department_rows = [
    ("DEP01", "Cardiology", 2, "Heart and blood pressure cases"),
    ("DEP02", "Neurology", 3, "Brain, nerves and headache cases"),
    ("DEP03", "Orthopedics", 1, "Bones, joints and fractures"),
    ("DEP04", "Pediatrics", 2, "Children health"),
    ("DEP05", "Gynecology", 3, "Women health and pregnancy care"),
    ("DEP06", "General Medicine", 1, "Fever, infection and routine checkups"),
    ("DEP07", "Dermatology", 2, "Skin problems"),
    ("DEP08", "Ophthalmology", 3, "Eye checkups and treatment"),
    ("DEP09", "ENT", 2, "Ear, nose and throat"),
    ("DEP10", "Emergency", 0, "Urgent cases and first treatment"),
]

conditions = {
    "DEP01": ["Hypertension", "Chest pain", "Irregular heartbeat", "High cholesterol"],
    "DEP02": ["Migraine", "Epilepsy review", "Back nerve pain", "Dizziness"],
    "DEP03": ["Fracture follow-up", "Knee pain", "Shoulder injury", "Arthritis"],
    "DEP04": ["Fever", "Chest infection", "Stomach infection", "Vaccination review"],
    "DEP05": ["Pregnancy checkup", "Anemia", "PCOS review", "Routine screening"],
    "DEP06": ["Viral fever", "Diabetes review", "Throat infection", "Weakness"],
    "DEP07": ["Eczema", "Acne", "Skin allergy", "Fungal infection"],
    "DEP08": ["Vision check", "Eye infection", "Cataract review", "Dry eyes"],
    "DEP09": ["Ear infection", "Sinusitis", "Tonsillitis", "Hearing review"],
    "DEP10": ["Minor injury", "High fever", "Breathing difficulty", "Road accident review"],
}

medicine_base = [
    ("Paracetamol", "Pain relief", "Tablet"), ("Ibuprofen", "Pain relief", "Tablet"),
    ("Amoxicillin", "Antibiotic", "Capsule"), ("Azithromycin", "Antibiotic", "Tablet"),
    ("Cetirizine", "Allergy", "Tablet"), ("Omeprazole", "Stomach", "Capsule"),
    ("Metformin", "Diabetes", "Tablet"), ("Amlodipine", "Blood pressure", "Tablet"),
    ("Losartan", "Blood pressure", "Tablet"), ("Atorvastatin", "Cholesterol", "Tablet"),
    ("Salbutamol", "Asthma", "Inhaler"), ("Montelukast", "Asthma", "Tablet"),
    ("Vitamin D", "Supplement", "Tablet"), ("Iron Supplement", "Supplement", "Tablet"),
    ("ORS", "Hydration", "Sachet"), ("Cough Syrup", "Cough", "Syrup"),
    ("Eye Drops", "Eye care", "Drops"), ("Ear Drops", "ENT", "Drops"),
    ("Antifungal Cream", "Skin", "Cream"), ("Hydrocortisone Cream", "Skin", "Cream"),
]
strengths = ["250mg", "500mg", "10mg", "20mg"]

lab_names = ["Complete Blood Count", "Blood Sugar Fasting", "HbA1c", "Lipid Profile", "Liver Function Test", "Kidney Function Test", "Urine Routine", "ECG", "Chest X-Ray", "Vitamin D Level", "Thyroid Profile", "Blood Pressure Monitoring"]


def person_name(index, female=None):
    if female is None:
        female = index % 2 == 0
    first = rng.choice(female_names if female else male_names)
    last = rng.choice(last_names)
    return f"{first} {last}", ("Female" if female else "Male")


def write_csv(name, fields, rows):
    with open(DATA / name, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


departments = [
    {"department_id": d[0], "name": d[1], "floor": d[2], "description": d[3]}
    for d in department_rows
]

doctors = []
doctor_id = 1
for dept in departments:
    for _ in range(6):
        name, gender = person_name(doctor_id)
        doctors.append({
            "doctor_id": f"DOC{doctor_id:03d}",
            "name": "Dr. " + name,
            "gender": gender,
            "department_id": dept["department_id"],
            "specialization": dept["name"],
            "experience_years": rng.randint(2, 28),
            "consultation_fee": rng.choice([1000, 1500, 2000, 2500, 3000]),
            "available_days": rng.choice(["Mon-Wed-Fri", "Tue-Thu-Sat", "Mon-Thu", "Wed-Sat"]),
        })
        doctor_id += 1

patients = []
for i in range(1, 501):
    name, gender = person_name(i)
    patients.append({
        "patient_id": f"PAT{i:04d}",
        "name": name,
        "gender": gender,
        "age": rng.randint(1, 88),
        "blood_group": rng.choice(blood_groups),
        "city": rng.choice(cities),
        "patient_type": rng.choice(["Regular", "Regular", "New"]),
        "registered_on": (date(2023, 1, 1) + timedelta(days=rng.randint(0, 700))).isoformat(),
    })

medicines = []
med_id = 1
for name, category, form in medicine_base:
    for strength in strengths:
        medicines.append({
            "medicine_id": f"MED{med_id:03d}",
            "name": f"{name} {strength}",
            "category": category,
            "form": form,
            "stock": rng.randint(40, 900),
            "unit_price": rng.choice([20, 35, 50, 80, 120, 180, 250, 400]),
        })
        med_id += 1

rooms = []
room_id = 1
wards = ["Medical Ward", "Surgical Ward", "Cardiac Ward", "Children Ward", "Gynecology Ward", "Emergency Ward", "Orthopedic Ward", "General Ward"]
for ward_index, ward in enumerate(wards):
    for number in range(1, 11):
        rooms.append({
            "room_id": f"ROOM{room_id:03d}",
            "room_number": f"{ward_index + 1}{number:02d}",
            "ward": ward,
            "floor": ward_index % 4,
            "beds": rng.choice([1, 2, 2, 4]),
            "room_type": rng.choice(["Private", "Semi-private", "General"]),
        })
        room_id += 1

appointments = []
diagnoses = []
prescriptions = []
lab_tests = []
start = date(2025, 1, 1)
prescription_id = 1
lab_id = 1

for i in range(1, 2501):
    patient = rng.choice(patients)
    doctor = rng.choice(doctors)
    dept_id = doctor["department_id"]
    visit_date = start + timedelta(days=rng.randint(0, 354))
    status = "Scheduled" if visit_date > date(2025, 12, 10) else rng.choices(["Completed", "Cancelled", "No-show"], weights=[88, 7, 5], k=1)[0]
    appointment_id = f"APP{i:05d}"
    appointments.append({
        "appointment_id": appointment_id,
        "patient_id": patient["patient_id"],
        "doctor_id": doctor["doctor_id"],
        "department_id": dept_id,
        "visit_date": visit_date.isoformat(),
        "visit_type": rng.choice(["Checkup", "Follow-up", "Consultation", "Emergency visit"]),
        "status": status,
        "fee_paid": doctor["consultation_fee"] if status == "Completed" else 0,
    })

    if status == "Completed":
        condition = rng.choice(conditions[dept_id])
        diagnoses.append({
            "diagnosis_id": f"DIA{i:05d}",
            "appointment_id": appointment_id,
            "patient_id": patient["patient_id"],
            "doctor_id": doctor["doctor_id"],
            "condition": condition,
            "severity": rng.choice(["Mild", "Mild", "Moderate", "Severe"]),
            "diagnosed_on": visit_date.isoformat(),
        })
        for medicine in rng.sample(medicines, rng.choice([1, 2, 2, 3, 3])):
            prescriptions.append({
                "prescription_id": f"PRE{prescription_id:05d}",
                "appointment_id": appointment_id,
                "patient_id": patient["patient_id"],
                "doctor_id": doctor["doctor_id"],
                "medicine_id": medicine["medicine_id"],
                "dosage": rng.choice(["1 tablet", "2 tablets", "5 ml", "1 capsule", "2 puffs"]),
                "frequency": rng.choice(["Once daily", "Twice daily", "Three times daily", "At night"]),
                "duration_days": rng.choice([3, 5, 7, 10, 14, 30]),
                "prescribed_on": visit_date.isoformat(),
            })
            prescription_id += 1
        for test_name in rng.sample(lab_names, rng.choice([0, 1, 1, 1, 2])):
            lab_status = rng.choices(["Completed", "Completed", "Pending"], k=1)[0]
            lab_tests.append({
                "lab_test_id": f"LAB{lab_id:05d}",
                "appointment_id": appointment_id,
                "patient_id": patient["patient_id"],
                "doctor_id": doctor["doctor_id"],
                "test_name": test_name,
                "status": lab_status,
                "ordered_on": visit_date.isoformat(),
                "result_value": "" if lab_status == "Pending" else rng.choice(["Normal", "Slightly high", "Slightly low", "Within range", "Needs review"]),
            })
            lab_id += 1

admissions = []
room_use = {}
patient_stays = {}
for i in range(1, 321):
    while True:
        patient = rng.choice(patients)
        room = rng.choice(rooms)
        admit_date = start + timedelta(days=rng.randint(328, 342) if i > 280 else rng.randint(0, 342))
        stay = rng.randint(1, 12)
        discharge = admit_date + timedelta(days=stay)
        end = min(discharge, date(2025, 12, 10))
        days = [admit_date + timedelta(days=d) for d in range((end - admit_date).days)]
        if any(admit_date < old_end and end > old_start for old_start, old_end in patient_stays.get(patient["patient_id"], [])):
            continue
        if any(room_use.get((room["room_id"], day), 0) >= room["beds"] for day in days):
            continue
        break
    patient_stays.setdefault(patient["patient_id"], []).append((admit_date, end))
    for day in days:
        room_use[(room["room_id"], day)] = room_use.get((room["room_id"], day), 0) + 1
    status = "Admitted" if discharge > date(2025, 12, 10) else "Discharged"
    admissions.append({
        "admission_id": f"ADM{i:04d}",
        "patient_id": patient["patient_id"],
        "room_id": room["room_id"],
        "admitted_on": admit_date.isoformat(),
        "discharged_on": "" if status == "Admitted" else discharge.isoformat(),
        "status": status,
        "reason": rng.choice(["Observation", "Surgery recovery", "Fever treatment", "Cardiac monitoring", "Fracture care", "General treatment"]),
    })

write_csv("departments.csv", list(departments[0]), departments)
write_csv("doctors.csv", list(doctors[0]), doctors)
write_csv("patients.csv", list(patients[0]), patients)
write_csv("appointments.csv", list(appointments[0]), appointments)
write_csv("diagnoses.csv", list(diagnoses[0]), diagnoses)
write_csv("medicines.csv", list(medicines[0]), medicines)
write_csv("prescriptions.csv", list(prescriptions[0]), prescriptions)
write_csv("lab_tests.csv", list(lab_tests[0]), lab_tests)
write_csv("rooms.csv", list(rooms[0]), rooms)
write_csv("admissions.csv", list(admissions[0]), admissions)

dept_names = {d["department_id"]: d["name"] for d in departments}
dept_workload = Counter(a["department_id"] for a in appointments if a["status"] == "Completed")
doctor_counts = Counter(a["doctor_id"] for a in appointments if a["status"] == "Completed")
medicine_counts = Counter(p["medicine_id"] for p in prescriptions)
medicine_names = {m["medicine_id"]: m["name"] for m in medicines}
doctor_names = {d["doctor_id"]: d["name"] for d in doctors}
patient_names = {p["patient_id"]: p["name"] for p in patients}

summary = {
    "departments": len(departments),
    "doctors": len(doctors),
    "patients": len(patients),
    "appointments": len(appointments),
    "completed_appointments": sum(1 for a in appointments if a["status"] == "Completed"),
    "diagnoses": len(diagnoses),
    "medicines": len(medicines),
    "prescriptions": len(prescriptions),
    "lab_tests": len(lab_tests),
    "pending_lab_tests": sum(1 for x in lab_tests if x["status"] == "Pending"),
    "rooms": len(rooms),
    "admissions": len(admissions),
    "currently_admitted": sum(1 for x in admissions if x["status"] == "Admitted"),
}

demo = {
    "summary": summary,
    "departments": [
        {"name": dept_names[dept_id], "completed_appointments": count}
        for dept_id, count in dept_workload.most_common()
    ],
    "doctors": [
        {**d, "department": dept_names[d["department_id"]], "completed_appointments": doctor_counts[d["doctor_id"]]}
        for d in doctors
    ],
    "patients": patients,
    "recent_appointments": [
        {**a, "patient": patient_names[a["patient_id"]], "doctor": doctor_names[a["doctor_id"]], "department": dept_names[a["department_id"]]}
        for a in sorted([a for a in appointments if a["visit_date"] <= "2025-12-10"], key=lambda x: x["visit_date"], reverse=True)[:80]
    ],
    "pending_labs": [
        {**x, "patient": patient_names[x["patient_id"]], "doctor": doctor_names[x["doctor_id"]]}
        for x in sorted([x for x in lab_tests if x["status"] == "Pending"], key=lambda x: x["ordered_on"])
    ][:40],
    "top_medicines": [
        {"name": medicine_names[mid], "prescriptions": count}
        for mid, count in medicine_counts.most_common(10)
    ],
}

(DATA / "summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
(APP / "data.js").write_text("window.HOSPITAL_DATA = " + json.dumps(demo, indent=2) + ";\n", encoding="utf-8")
print(json.dumps(summary, indent=2))
