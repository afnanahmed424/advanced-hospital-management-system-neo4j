# Advanced Hospital Management System - Neo4j

This is my Advanced DBMS semester project work from Spring 2025. In Database Systems I had made a hospital management system with SQL Server. For Advanced DBMS, I extended the same idea with NoSQL and Neo4j, because hospital data has many relationships: patients meet doctors, doctors work in departments, appointments produce diagnoses, prescriptions connect patients with medicines, and lab tests are ordered during visits.

This repository is rebuilt and documented for my portfolio from that project idea. I do not remember every exact feature of the original submission, so this version should be read as a rebuilt/extended version, not as a claim that every feature here was certainly present in the original.

## Graph model

Main nodes:

- `Department`
- `Doctor`
- `Patient`
- `Appointment`
- `Diagnosis`
- `Medicine`
- `Prescription`
- `LabTest`
- `Room`
- `Admission`

Main relationships:

```text
(Doctor)-[:WORKS_IN]->(Department)
(Patient)-[:HAS_APPOINTMENT]->(Appointment)
(Appointment)-[:WITH_DOCTOR]->(Doctor)
(Appointment)-[:IN_DEPARTMENT]->(Department)
(Appointment)-[:RESULTED_IN]->(Diagnosis)
(Patient)-[:DIAGNOSED_WITH]->(Diagnosis)
(Appointment)-[:HAS_PRESCRIPTION]->(Prescription)
(Prescription)-[:OF_MEDICINE]->(Medicine)
(Appointment)-[:HAS_LAB_TEST]->(LabTest)
(Patient)-[:HAS_ADMISSION]->(Admission)
(Admission)-[:IN_ROOM]->(Room)
(Doctor)-[:DIAGNOSED]->(Diagnosis)
(Doctor)-[:PRESCRIBED]->(Prescription)
(Prescription)-[:FOR_PATIENT]->(Patient)
(Doctor)-[:ORDERED]->(LabTest)
(LabTest)-[:FOR_PATIENT]->(Patient)
```

## Test data

The data is synthetic and generated with a fixed seed, so it can be generated again in the same form. It is kept large enough for query testing.

| Data | Rows |
|---|---:|
| Departments | 10 |
| Doctors | 60 |
| Patients | 500 |
| Appointments | 2,500 |
| Completed appointments | 2,127 |
| Diagnoses | 2,127 |
| Medicines | 80 |
| Prescriptions | 4,674 |
| Lab tests | 2,111 |
| Pending lab tests | 656 |
| Rooms | 80 |
| Admissions | 320 |

Generate the data again with:

```bash
python3 tools/generate_data.py
```

## Load into Neo4j

You need a running Neo4j database for the Cypher part.

1. Copy all CSV files from `data/` into Neo4j's import folder.
   - Neo4j Desktop: open the database menu and use the import folder option.
   - Local Neo4j installation: the folder is usually named `import` inside the Neo4j home directory.
2. Run `cypher/01_constraints.cypher` first. This creates uniqueness constraints and lookup indexes before loading.
3. Run `cypher/02_load_data.cypher`. It uses `LOAD CSV` and `MERGE` on IDs, so loading again should not duplicate the same nodes.
4. Run queries from `cypher/03_queries.cypher`.

Some queries use parameters. In Neo4j Browser, set them like this:

```cypher
:param patient_id => 'PAT0001'
:param doctor_id => 'DOC001'
:param medicine_id => 'MED001'
:param search_text => 'Ahmed'
```

## Queries included

- Full history of one patient
- Patients treated by one doctor
- Department workload and fees collected
- Prescription history of one medicine
- Pending lab tests
- Busiest doctors
- Most common diagnoses
- Patients who visited more than one department
- Current room occupancy
- Doctors who prescribed the same medicine most often
- Patient search by name
- Patient to medicine graph path

## Demo page

The `app/` folder has a small static demo page using generated summary and sample data. Open this file in a browser:

```text
app/index.html
```

It shows hospital counts, doctor/patient search, department workload, most prescribed medicines, recent appointments and pending lab tests. It does not connect directly to Neo4j; it is only for checking the generated data visually.

## Validation

Run:

```bash
python3 tests/validate_data.py
```

The validation script checks row counts, unique IDs, foreign-key style links between CSV files, valid statuses and dates, summary counts, demo data, and the main Cypher sections.

## Limitations

- All names and records are synthetic test data.
- The demo page uses generated sample data and does not talk to a live Neo4j server.
- The Cypher load needs the CSV files to be placed in Neo4j's import folder.
- This is a semester project rebuild, not a hospital production system.
