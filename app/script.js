const data = window.HOSPITAL_DATA;

function esc(value) {
  return String(value ?? "").replace(/[&<>"']/g, ch => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"
  }[ch]));
}

const statItems = [
  ["Patients", data.summary.patients],
  ["Doctors", data.summary.doctors],
  ["Appointments", data.summary.appointments],
  ["Prescriptions", data.summary.prescriptions],
  ["Lab tests", data.summary.lab_tests],
  ["Pending labs", data.summary.pending_lab_tests],
  ["Rooms", data.summary.rooms],
  ["Admissions", data.summary.admissions]
];

document.getElementById("stats").innerHTML = statItems.map(([label, value]) =>
  `<div class="stat"><strong>${esc(Number(value || 0).toLocaleString())}</strong><span>${esc(label)}</span></div>`
).join("");

function bars(elementId, rows, labelKey, valueKey) {
  const max = Math.max(1, ...rows.map(row => Number(row[valueKey]) || 0));
  document.getElementById(elementId).innerHTML = rows.map(row => `
    <div class="bar-row">
      <span>${esc(row[labelKey])}</span>
      <span class="bar"><i style="width:${Math.round((Number(row[valueKey]) || 0) / max * 100)}%"></i></span>
      <strong>${esc(row[valueKey])}</strong>
    </div>`).join("");
}

bars("departments", data.departments, "name", "completed_appointments");
bars("medicines", data.top_medicines, "name", "prescriptions");

function showSearch() {
  const text = document.getElementById("searchBox").value.trim().toLowerCase();
  const type = document.getElementById("searchType").value;
  let rows = data[type].filter(row =>
    Object.values(row).join(" ").toLowerCase().includes(text)
  ).slice(0, 12);

  if (!rows.length) {
    document.getElementById("searchResults").innerHTML = "<p>No matching record found.</p>";
    return;
  }

  document.getElementById("searchResults").innerHTML = rows.map(row => {
    if (type === "doctors") {
      return `<div class="result"><strong>${esc(row.name)}</strong><div class="muted">${esc(row.department)} | ${esc(row.experience_years)} years experience | ${esc(row.completed_appointments)} completed appointments | ${esc(row.available_days)}</div></div>`;
    }
    return `<div class="result"><strong>${esc(row.name)}</strong><div class="muted">${esc(row.patient_id)} | ${esc(row.age)} years | ${esc(row.gender)} | ${esc(row.blood_group)} | ${esc(row.city)} | ${esc(row.patient_type)} patient</div></div>`;
  }).join("");
}

document.getElementById("searchBox").addEventListener("input", showSearch);
document.getElementById("searchType").addEventListener("change", showSearch);
showSearch();

document.getElementById("appointments").innerHTML = data.recent_appointments.slice(0, 15).map(row => `
  <tr>
    <td>${esc(row.visit_date)}</td><td>${esc(row.patient)}</td><td>${esc(row.doctor)}</td>
    <td>${esc(row.department)}</td><td>${esc(row.visit_type)}</td><td>${esc(row.status)}</td>
  </tr>`).join("");

document.getElementById("pendingLabs").innerHTML = data.pending_labs.slice(0, 12).map(row => `
  <div class="result"><strong>${esc(row.test_name)}</strong>
  <div class="muted">${esc(row.lab_test_id)} | ${esc(row.patient)} | Ordered by ${esc(row.doctor)} on ${esc(row.ordered_on)}</div></div>
`).join("");
