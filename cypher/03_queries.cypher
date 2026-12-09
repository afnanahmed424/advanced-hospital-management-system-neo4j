// Hospital graph queries.
// In Neo4j Browser, set parameters first, for example:
// :param patient_id => 'PAT0001'
// :param doctor_id => 'DOC001'
// :param medicine_id => 'MED001'
// :param search_text => 'Ahmed'

// 1. Full history of one patient
MATCH (p:Patient {patient_id: $patient_id})-[:HAS_APPOINTMENT]->(a:Appointment)
MATCH (a)-[:WITH_DOCTOR]->(doc:Doctor)-[:WORKS_IN]->(dept:Department)
OPTIONAL MATCH (a)-[:RESULTED_IN]->(d:Diagnosis)
OPTIONAL MATCH (a)-[:HAS_PRESCRIPTION]->(pr:Prescription)-[:OF_MEDICINE]->(m:Medicine)
OPTIONAL MATCH (a)-[:HAS_LAB_TEST]->(lab:LabTest)
RETURN p.name AS patient, a.visit_date AS visit_date, a.status AS status,
       doc.name AS doctor, dept.name AS department, d.condition AS diagnosis,
       collect(DISTINCT m.name) AS medicines,
       collect(DISTINCT lab.test_name + ' (' + lab.status + ')') AS lab_tests
ORDER BY visit_date DESC;

// 2. Patients treated by one doctor
MATCH (doc:Doctor {doctor_id: $doctor_id})<-[:WITH_DOCTOR]-(a:Appointment)<-[:HAS_APPOINTMENT]-(p:Patient)
WHERE a.status = 'Completed'
RETURN doc.name AS doctor, p.patient_id AS patient_id, p.name AS patient,
       count(a) AS visits, max(a.visit_date) AS last_visit
ORDER BY visits DESC, patient;

// 3. Department workload
MATCH (dept:Department)<-[:IN_DEPARTMENT]-(a:Appointment)
WHERE a.status = 'Completed'
RETURN dept.name AS department, count(a) AS completed_appointments,
       sum(a.fee_paid) AS fees_collected
ORDER BY completed_appointments DESC;

// 4. Prescription history of one medicine
MATCH (m:Medicine {medicine_id: $medicine_id})<-[:OF_MEDICINE]-(pr:Prescription)
MATCH (pr)-[:FOR_PATIENT]->(p:Patient)
MATCH (doc:Doctor)-[:PRESCRIBED]->(pr)
RETURN m.name AS medicine, pr.prescribed_on AS prescribed_on,
       p.name AS patient, doc.name AS doctor,
       pr.dosage AS dosage, pr.frequency AS frequency,
       pr.duration_days AS duration_days
ORDER BY prescribed_on DESC
LIMIT 50;

// 5. Pending lab tests, oldest first
MATCH (lab:LabTest {status: 'Pending'})-[:FOR_PATIENT]->(p:Patient)
MATCH (doc:Doctor)-[:ORDERED]->(lab)
RETURN lab.lab_test_id AS lab_test_id, lab.test_name AS test,
       lab.ordered_on AS ordered_on, p.name AS patient, doc.name AS doctor
ORDER BY ordered_on
LIMIT 50;

// 6. Busiest doctors
MATCH (doc:Doctor)<-[:WITH_DOCTOR]-(a:Appointment {status: 'Completed'})
MATCH (doc)-[:WORKS_IN]->(dept:Department)
RETURN doc.name AS doctor, dept.name AS department,
       count(a) AS completed_appointments
ORDER BY completed_appointments DESC
LIMIT 10;

// 7. Most common diagnoses
MATCH (d:Diagnosis)
RETURN d.condition AS condition, count(*) AS total
ORDER BY total DESC
LIMIT 10;

// 8. Patients who visited more than one department
MATCH (p:Patient)-[:HAS_APPOINTMENT]->(a:Appointment {status: 'Completed'})-[:IN_DEPARTMENT]->(dept:Department)
WITH p, collect(DISTINCT dept.name) AS departments
WHERE size(departments) > 1
RETURN p.patient_id AS patient_id, p.name AS patient, departments
ORDER BY size(departments) DESC, patient
LIMIT 25;

// 9. Current room occupancy
MATCH (ad:Admission {status: 'Admitted'})-[:IN_ROOM]->(r:Room)
MATCH (p:Patient)-[:HAS_ADMISSION]->(ad)
RETURN r.ward AS ward, r.room_number AS room, p.name AS patient,
       ad.admitted_on AS admitted_on, ad.reason AS reason
ORDER BY ward, room;

// 10. Doctors who prescribed the same medicine most often
MATCH (doc:Doctor)-[:PRESCRIBED]->(pr:Prescription)-[:OF_MEDICINE]->(m:Medicine)
RETURN m.name AS medicine, doc.name AS doctor, count(pr) AS prescriptions
ORDER BY prescriptions DESC
LIMIT 15;

// 11. Search patients by part of name
MATCH (p:Patient)
WHERE toLower(p.name) CONTAINS toLower($search_text)
RETURN p.patient_id, p.name, p.age, p.gender, p.city
ORDER BY p.name
LIMIT 25;

// 12. Graph path from a patient to medicines through visits
MATCH path = (p:Patient {patient_id: $patient_id})-[:HAS_APPOINTMENT]->(:Appointment)
             -[:HAS_PRESCRIPTION]->(:Prescription)-[:OF_MEDICINE]->(m:Medicine)
RETURN p.name AS patient, m.name AS medicine, count(path) AS times_prescribed
ORDER BY times_prescribed DESC;
