// Run this before loading data.
// Uniqueness constraints also give MERGE an index to use.

CREATE CONSTRAINT department_id IF NOT EXISTS
FOR (n:Department) REQUIRE n.department_id IS UNIQUE;

CREATE CONSTRAINT doctor_id IF NOT EXISTS
FOR (n:Doctor) REQUIRE n.doctor_id IS UNIQUE;

CREATE CONSTRAINT patient_id IF NOT EXISTS
FOR (n:Patient) REQUIRE n.patient_id IS UNIQUE;

CREATE CONSTRAINT appointment_id IF NOT EXISTS
FOR (n:Appointment) REQUIRE n.appointment_id IS UNIQUE;

CREATE CONSTRAINT diagnosis_id IF NOT EXISTS
FOR (n:Diagnosis) REQUIRE n.diagnosis_id IS UNIQUE;

CREATE CONSTRAINT medicine_id IF NOT EXISTS
FOR (n:Medicine) REQUIRE n.medicine_id IS UNIQUE;

CREATE CONSTRAINT prescription_id IF NOT EXISTS
FOR (n:Prescription) REQUIRE n.prescription_id IS UNIQUE;

CREATE CONSTRAINT lab_test_id IF NOT EXISTS
FOR (n:LabTest) REQUIRE n.lab_test_id IS UNIQUE;

CREATE CONSTRAINT room_id IF NOT EXISTS
FOR (n:Room) REQUIRE n.room_id IS UNIQUE;

CREATE CONSTRAINT admission_id IF NOT EXISTS
FOR (n:Admission) REQUIRE n.admission_id IS UNIQUE;

// Extra lookup indexes used by the query file.
CREATE INDEX patient_name IF NOT EXISTS
FOR (n:Patient) ON (n.name);

CREATE INDEX doctor_name IF NOT EXISTS
FOR (n:Doctor) ON (n.name);

CREATE INDEX appointment_date IF NOT EXISTS
FOR (n:Appointment) ON (n.visit_date);

CREATE INDEX appointment_status IF NOT EXISTS
FOR (n:Appointment) ON (n.status);

CREATE INDEX lab_test_status IF NOT EXISTS
FOR (n:LabTest) ON (n.status);

CREATE INDEX diagnosis_condition IF NOT EXISTS
FOR (n:Diagnosis) ON (n.condition);
