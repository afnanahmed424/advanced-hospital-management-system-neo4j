// Copy every CSV file from the data folder into Neo4j's import folder first.
// Then run 01_constraints.cypher and this file.
// MERGE is used on IDs, so running the load again does not duplicate nodes.

LOAD CSV WITH HEADERS FROM 'file:///departments.csv' AS row
MERGE (d:Department {department_id: row.department_id})
SET d.name = row.name,
    d.floor = toInteger(row.floor),
    d.description = row.description;

LOAD CSV WITH HEADERS FROM 'file:///doctors.csv' AS row
MERGE (doc:Doctor {doctor_id: row.doctor_id})
SET doc.name = row.name,
    doc.gender = row.gender,
    doc.specialization = row.specialization,
    doc.experience_years = toInteger(row.experience_years),
    doc.consultation_fee = toInteger(row.consultation_fee),
    doc.available_days = row.available_days
WITH doc, row
MATCH (dept:Department {department_id: row.department_id})
MERGE (doc)-[:WORKS_IN]->(dept);

LOAD CSV WITH HEADERS FROM 'file:///patients.csv' AS row
MERGE (p:Patient {patient_id: row.patient_id})
SET p.name = row.name,
    p.gender = row.gender,
    p.age = toInteger(row.age),
    p.blood_group = row.blood_group,
    p.city = row.city,
    p.patient_type = row.patient_type,
    p.registered_on = date(row.registered_on);

LOAD CSV WITH HEADERS FROM 'file:///medicines.csv' AS row
MERGE (m:Medicine {medicine_id: row.medicine_id})
SET m.name = row.name,
    m.category = row.category,
    m.form = row.form,
    m.stock = toInteger(row.stock),
    m.unit_price = toInteger(row.unit_price);

LOAD CSV WITH HEADERS FROM 'file:///rooms.csv' AS row
MERGE (r:Room {room_id: row.room_id})
SET r.room_number = row.room_number,
    r.ward = row.ward,
    r.floor = toInteger(row.floor),
    r.beds = toInteger(row.beds),
    r.room_type = row.room_type;

LOAD CSV WITH HEADERS FROM 'file:///appointments.csv' AS row
MERGE (a:Appointment {appointment_id: row.appointment_id})
SET a.visit_date = date(row.visit_date),
    a.visit_type = row.visit_type,
    a.status = row.status,
    a.fee_paid = toInteger(row.fee_paid)
WITH a, row
MATCH (p:Patient {patient_id: row.patient_id})
MATCH (doc:Doctor {doctor_id: row.doctor_id})
MATCH (dept:Department {department_id: row.department_id})
MERGE (p)-[:HAS_APPOINTMENT]->(a)
MERGE (a)-[:WITH_DOCTOR]->(doc)
MERGE (a)-[:IN_DEPARTMENT]->(dept);

LOAD CSV WITH HEADERS FROM 'file:///diagnoses.csv' AS row
MERGE (d:Diagnosis {diagnosis_id: row.diagnosis_id})
SET d.condition = row.condition,
    d.severity = row.severity,
    d.diagnosed_on = date(row.diagnosed_on)
WITH d, row
MATCH (a:Appointment {appointment_id: row.appointment_id})
MATCH (p:Patient {patient_id: row.patient_id})
MATCH (doc:Doctor {doctor_id: row.doctor_id})
MERGE (a)-[:RESULTED_IN]->(d)
MERGE (p)-[:DIAGNOSED_WITH]->(d)
MERGE (doc)-[:DIAGNOSED]->(d);

LOAD CSV WITH HEADERS FROM 'file:///prescriptions.csv' AS row
MERGE (pr:Prescription {prescription_id: row.prescription_id})
SET pr.dosage = row.dosage,
    pr.frequency = row.frequency,
    pr.duration_days = toInteger(row.duration_days),
    pr.prescribed_on = date(row.prescribed_on)
WITH pr, row
MATCH (a:Appointment {appointment_id: row.appointment_id})
MATCH (p:Patient {patient_id: row.patient_id})
MATCH (doc:Doctor {doctor_id: row.doctor_id})
MATCH (m:Medicine {medicine_id: row.medicine_id})
MERGE (a)-[:HAS_PRESCRIPTION]->(pr)
MERGE (doc)-[:PRESCRIBED]->(pr)
MERGE (pr)-[:FOR_PATIENT]->(p)
MERGE (pr)-[:OF_MEDICINE]->(m);

LOAD CSV WITH HEADERS FROM 'file:///lab_tests.csv' AS row
MERGE (lab:LabTest {lab_test_id: row.lab_test_id})
SET lab.test_name = row.test_name,
    lab.status = row.status,
    lab.ordered_on = date(row.ordered_on),
    lab.result_value = CASE WHEN row.result_value = '' THEN null ELSE row.result_value END
WITH lab, row
MATCH (a:Appointment {appointment_id: row.appointment_id})
MATCH (p:Patient {patient_id: row.patient_id})
MATCH (doc:Doctor {doctor_id: row.doctor_id})
MERGE (a)-[:HAS_LAB_TEST]->(lab)
MERGE (doc)-[:ORDERED]->(lab)
MERGE (lab)-[:FOR_PATIENT]->(p);

LOAD CSV WITH HEADERS FROM 'file:///admissions.csv' AS row
MERGE (ad:Admission {admission_id: row.admission_id})
SET ad.admitted_on = date(row.admitted_on),
    ad.discharged_on = CASE WHEN row.discharged_on = '' THEN null ELSE date(row.discharged_on) END,
    ad.status = row.status,
    ad.reason = row.reason
WITH ad, row
MATCH (p:Patient {patient_id: row.patient_id})
MATCH (r:Room {room_id: row.room_id})
MERGE (p)-[:HAS_ADMISSION]->(ad)
MERGE (ad)-[:IN_ROOM]->(r);

// Quick counts after loading.
MATCH (n)
RETURN labels(n)[0] AS label, count(*) AS total
ORDER BY label;
