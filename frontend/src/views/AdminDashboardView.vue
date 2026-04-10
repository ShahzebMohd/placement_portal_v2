<template>
  <div class="admin-dashboard">
    <div class="page-header">
      <div>
        <h1>Admin Dashboard</h1>
        <p class="subtitle">Manage companies, students, drives, applications, and monthly reports.</p>
      </div>

      <div class="header-actions">
        <input
          v-model="searchQuery"
          type="text"
          class="search-input"
          placeholder="student, organizations"
        />
        <button class="search-btn" @click="applySearch">Search</button>
        <button class="report-btn" @click="generateAndDownloadReport" :disabled="reportLoading">
          {{ reportLoading ? reportButtonText : "Generate Monthly Report" }}
        </button>
      </div>
    </div>

    <p v-if="reportMessage" class="report-message">{{ reportMessage }}</p>
    <p v-if="error" class="error-text">{{ error }}</p>

    <div class="section-card">
      <div class="section-title">Registered Companies</div>
      <div v-if="filteredCompanies.length === 0" class="empty-box">No companies found.</div>
      <div v-else class="list-box">
        <div class="list-row" v-for="company in filteredCompanies" :key="`company-${company.id}`">
          <div class="list-main">
            <div class="list-name">{{ getCompanyName(company) }}</div>
            <div class="list-sub">
              {{ company.email || company.user?.email || company.user_email || "No email" }}
            </div>
          </div>
          <div class="row-actions">
            <span class="status-tag" :class="statusClass(company.approval_status || company.status)">
              {{ company.approval_status || company.status || "unknown" }}
            </span>
            <button class="danger-btn" @click="blacklistCompany(company.id)">
              {{ company.is_blacklisted || company.user?.is_blacklisted ? "Unblacklist" : "Blacklist" }}
            </button>
          </div>
        </div>
      </div>
    </div>

    <div class="section-card">
      <div class="section-title">Registered Students</div>
      <div v-if="filteredStudents.length === 0" class="empty-box">No students found.</div>
      <div v-else class="list-box">
        <div class="list-row" v-for="student in filteredStudents" :key="`student-${student.id}`">
          <div class="list-main">
            <div class="list-name">{{ getStudentName(student) }}</div>
            <div class="list-sub">
              {{ student.email || student.user?.email || student.user_email || "No email" }}
              <span v-if="student.branch || student.department">
                • {{ student.branch || student.department }}
              </span>
            </div>
          </div>
          <div class="row-actions">
            <button class="danger-btn" @click="blacklistStudent(student.id)">
              {{ student.is_blacklisted || student.user?.is_blacklisted ? "Unblacklist" : "Blacklist" }}
            </button>
          </div>
        </div>
      </div>
    </div>

    <div class="section-card">
      <div class="section-title">Company Applications</div>
      <div v-if="pendingCompanies.length === 0" class="empty-box">No pending company applications.</div>
      <div v-else class="list-box">
        <div class="list-row" v-for="company in pendingCompanies" :key="`pending-company-${company.id}`">
          <div class="list-main">
            <div class="list-name">{{ getCompanyName(company) }}</div>
            <div class="list-sub">
              {{ company.email || company.user?.email || company.user_email || "No email" }}
            </div>
          </div>
          <div class="row-actions">
            <button class="success-btn" @click="approveCompany(company.id)">Approve</button>
            <button class="reject-btn" @click="rejectCompany(company.id)">Reject</button>
          </div>
        </div>
      </div>
    </div>

    <div class="section-card">
      <div class="section-title">Pending Drives</div>
      <div v-if="pendingDrives.length === 0" class="empty-box">No pending drives.</div>
      <div v-else class="table-wrap">
        <table class="dashboard-table">
          <thead>
            <tr>
              <th>Sr No.</th>
              <th>Drive Name</th>
              <th>Company</th>
              <th>Deadline</th>
              <th>Status</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="(drive, index) in pendingDrives" :key="`pending-drive-${drive.id}`">
              <td>{{ index + 1 }}</td>
              <td>{{ getDriveTitle(drive) }}</td>
              <td>{{ getDriveCompanyName(drive) }}</td>
              <td>{{ drive.application_deadline || drive.drive_date || drive.date || "—" }}</td>
              <td>
                <span class="status-tag" :class="statusClass(drive.status || drive.approval_status)">
                  {{ drive.status || drive.approval_status || "unknown" }}
                </span>
              </td>
              <td class="table-actions">
                <button class="info-btn" @click="viewDriveDetails(drive)">View Details</button>
                <button class="success-btn" @click="approveDrive(drive.id)">Approve</button>
                <button class="reject-btn" @click="rejectDrive(drive.id)">Reject</button>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <div class="section-card">
      <div class="section-title">Ongoing Drives</div>
      <div v-if="ongoingDrives.length === 0" class="empty-box">No ongoing drives found.</div>
      <div v-else class="table-wrap">
        <table class="dashboard-table">
          <thead>
            <tr>
              <th>Sr No.</th>
              <th>Drive Name</th>
              <th>Company</th>
              <th>Deadline</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="(drive, index) in ongoingDrives" :key="`ongoing-drive-${drive.id}`">
              <td>{{ index + 1 }}</td>
              <td>{{ getDriveTitle(drive) }}</td>
              <td>{{ getDriveCompanyName(drive) }}</td>
              <td>{{ drive.application_deadline || drive.drive_date || drive.date || "—" }}</td>
              <td class="table-actions">
                <button class="info-btn" @click="viewDriveDetails(drive)">View Details</button>
                
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <div class="section-card">
      <div class="section-title">Student Applications</div>
      <div v-if="applications.length === 0" class="empty-box">No student applications found.</div>
      <div v-else class="table-wrap">
        <table class="dashboard-table">
          <thead>
            <tr>
              <th>Sr No.</th>
              <th>Name</th>
              <th>Drive</th>
              <th>Company</th>
              <th>Date</th>
              <th>Action</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="(application, index) in applications" :key="`application-${application.id}`">
              <td>{{ index + 1 }}</td>
              <td>{{ getApplicationStudentName(application) }}</td>
              <td>{{ getApplicationDriveName(application) }}</td>
              <td>{{ getApplicationCompanyName(application) }}</td>
              <td>{{ application.applied_at || application.created_at || application.date || "—" }}</td>
              <td>
                <button class="info-btn" @click="viewApplication(application)">View</button>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <div v-if="selectedDrive" class="modal-overlay" @click.self="selectedDrive = null">
      <div class="modal-card">
        <h2>{{ getDriveTitle(selectedDrive) }}</h2>
        <p><strong>Job Title:</strong> {{ selectedDrive.job_title || getDriveTitle(selectedDrive) }}</p>
        <p><strong>Company:</strong> {{ getDriveCompanyName(selectedDrive) }}</p>
        <p><strong>Description:</strong> {{ selectedDrive.description || selectedDrive.job_description || "No description" }}</p>
        <p><strong>Salary:</strong> {{ selectedDrive.salary || selectedDrive.ctc || "Not specified" }}</p>
        <p><strong>Location:</strong> {{ selectedDrive.location || "Not specified" }}</p>
        <p><strong>Status:</strong> {{ selectedDrive.status || selectedDrive.approval_status || "Not specified" }}</p>
        <div class="modal-actions">
          <button class="search-btn" @click="selectedDrive = null">Go Back</button>
        </div>
      </div>
    </div>

    <div v-if="selectedApplication" class="modal-overlay" @click.self="selectedApplication = null">
      <div class="modal-card">
        <h2>Student Application</h2>
        <p><strong>Student Name:</strong> {{ getApplicationStudentName(selectedApplication) }}</p>
        <p><strong>Department:</strong> {{ getApplicationStudentDept(selectedApplication) }}</p>
        <p><strong>Drive:</strong> {{ getApplicationDriveName(selectedApplication) }}</p>
        <p><strong>Job Title:</strong> {{ getApplicationJobTitle(selectedApplication) }}</p>
        <div class="modal-actions">
          <button class="info-btn" @click="viewResume(selectedApplication)">View Resume</button>
          <button class="search-btn" @click="selectedApplication = null">Back</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onBeforeUnmount } from "vue";

const apiBase = "http://127.0.0.1:5001";

const companies = ref([]);
const students = ref([]);
const drives = ref([]);
const applications = ref([]);

const searchQuery = ref("");
const error = ref("");

const selectedDrive = ref(null);
const selectedApplication = ref(null);

const reportLoading = ref(false);
const reportMessage = ref("");
const reportButtonText = ref("Generating...");
let pollInterval = null;

function getToken() {
  return localStorage.getItem("token") || localStorage.getItem("access_token") || "";
}

function getAuthHeaders(json = false) {
  const token = getToken();
  const headers = {
    Authorization: `Bearer ${token}`,
  };
  if (json) headers["Content-Type"] = "application/json";
  return headers;
}

async function fetchJson(url, options = {}) {
  const res = await fetch(url, options);
  if (!res.ok) {
    let msg = "Request failed";
    try {
      const data = await res.json();
      msg = data.msg || data.message || JSON.stringify(data);
    } catch {
      msg = await res.text();
    }
    throw new Error(msg || "Request failed");
  }
  return res.json();
}

function getCompanyName(company) {
  return (
    company.company_name ||
    company.name ||
    company.user?.full_name ||
    company.full_name ||
    company.organization_name ||
    "Unnamed Company"
  );
}

function getStudentName(student) {
  return (
    student.full_name ||
    student.user?.full_name ||
    student.student_name ||
    student.name ||
    `${student.first_name || ""} ${student.last_name || ""}`.trim() ||
    "Unnamed Student"
  );
}

function getDriveTitle(drive) {
  return drive.title || drive.job_title || drive.role || drive.name || "Unnamed Drive";
}

function getDriveCompanyName(drive) {
  if (typeof drive.company === "object" && drive.company) {
    return (
      drive.company.company_name ||
      drive.company.name ||
      drive.company.user?.full_name ||
      drive.company.full_name ||
      "Unknown Company"
    );
  }
  return drive.company_name || drive.company || "Unknown Company";
}

function getApplicationStudentName(application) {
  if (application.student && typeof application.student === "object") {
    return getStudentName(application.student);
  }
  return (
    application.student_name ||
    application.applicant_name ||
    application.name ||
    "Unknown Student"
  );
}

function getApplicationDriveName(application) {
  if (application.drive && typeof application.drive === "object") {
    return getDriveTitle(application.drive);
  }
  return application.drive_name || application.job_title || application.title || "Unknown Drive";
}

function getApplicationCompanyName(application) {
  if (application.company && typeof application.company === "object") {
    return (
      application.company.company_name ||
      application.company.user?.full_name ||
      application.company.name ||
      "Unknown Company"
    );
  }
  return "Unknown Company";
}

function getApplicationStudentDept(application) {
  if (application.student_profile && typeof application.student_profile === "object") {
    return (
      application.student_profile.branch ||
      application.student_profile.department ||
      "Not specified"
    );
  }
  return "Not specified";
}

function getApplicationJobTitle(application) {
  if (application.drive && typeof application.drive === "object") {
    return application.drive.job_title || getDriveTitle(application.drive);
  }
  return application.job_title || application.drive_name || "Not specified";
}

function statusClass(status) {
  const value = (status || "").toLowerCase();
  if (value === "approved") return "status-approved";
  if (value === "pending") return "status-pending";
  if (value === "rejected") return "status-rejected";
  return "status-default";
}

const filteredCompanies = computed(() => {
  const q = searchQuery.value.trim().toLowerCase();
  if (!q) return companies.value;
  return companies.value.filter((c) =>
    [getCompanyName(c), c.email, c.user?.email, c.status, c.approval_status]
      .filter(Boolean)
      .some((v) => String(v).toLowerCase().includes(q))
  );
});

const filteredStudents = computed(() => {
  const q = searchQuery.value.trim().toLowerCase();
  if (!q) return students.value;
  return students.value.filter((s) =>
    [getStudentName(s), s.email, s.user?.email, s.branch, s.department]
      .filter(Boolean)
      .some((v) => String(v).toLowerCase().includes(q))
  );
});

const pendingCompanies = computed(() =>
  companies.value.filter((c) => (c.approval_status || c.status || "").toLowerCase() === "pending")
);

const pendingDrives = computed(() =>
  drives.value.filter((d) => (d.status || d.approval_status || "").toLowerCase() === "pending")
);

const ongoingDrives = computed(() =>
  drives.value.filter((d) => {
    const status = (d.status || d.approval_status || "").toLowerCase();
    return status === "approved" || status === "ongoing" || status === "active";
  })
);

function applySearch() {}

async function loadDashboard() {
  error.value = "";
  try {
    const [studentsData, companiesData, drivesData, applicationsData] = await Promise.all([
      fetchJson(`${apiBase}/api/admin/students`, { headers: getAuthHeaders() }),
      fetchJson(`${apiBase}/api/admin/companies`, { headers: getAuthHeaders() }),
      fetchJson(`${apiBase}/api/admin/drives`, { headers: getAuthHeaders() }),
      fetchJson(`${apiBase}/api/admin/applications`, { headers: getAuthHeaders() }),
    ]);

    students.value = studentsData.students || studentsData.data || studentsData || [];
    companies.value = companiesData.companies || companiesData.data || companiesData || [];
    drives.value = drivesData.drives || drivesData.data || drivesData || [];
    applications.value =
      applicationsData.applications || applicationsData.data || applicationsData || [];
  } catch (err) {
    error.value = err.message || "Failed to load dashboard";
  }
}

async function approveCompany(id) {
  try {
    await fetchJson(`${apiBase}/api/admin/companies/${id}/approve`, {
      method: "POST",
      headers: getAuthHeaders(true),
    });
    await loadDashboard();
  } catch (err) {
    error.value = err.message || "Failed to approve company";
  }
}

async function rejectCompany(id) {
  try {
    await fetchJson(`${apiBase}/api/admin/companies/${id}/reject`, {
      method: "POST",
      headers: getAuthHeaders(true),
    });
    await loadDashboard();
  } catch (err) {
    error.value = err.message || "Failed to reject company";
  }
}

async function approveDrive(id) {
  try {
    await fetchJson(`${apiBase}/api/admin/drives/${id}/approve`, {
      method: "POST",
      headers: getAuthHeaders(true),
    });
    await loadDashboard();
  } catch (err) {
    error.value = err.message || "Failed to approve drive";
  }
}

async function rejectDrive(id) {
  try {
    await fetchJson(`${apiBase}/api/admin/drives/${id}/reject`, {
      method: "POST",
      headers: getAuthHeaders(true),
    });
    await loadDashboard();
  } catch (err) {
    error.value = err.message || "Failed to reject drive";
  }
}

async function blacklistCompany(id) {
  try {
    await fetchJson(`${apiBase}/api/admin/companies/${id}/blacklist`, {
      method: "POST",
      headers: getAuthHeaders(true),
    });
    await loadDashboard();
  } catch (err) {
    error.value = err.message || "Failed to blacklist company";
  }
}

async function blacklistStudent(studentId) {
  try {
    const student = students.value.find((s) => s.id === studentId);
    const userId = student?.user_id || student?.user?.id;

    if (!userId) {
      throw new Error("Student user_id not found");
    }

    await fetchJson(`${apiBase}/api/admin/users/${userId}/toggle-blacklist`, {
      method: "POST",
      headers: getAuthHeaders(true),
    });

    await loadDashboard();
  } catch (err) {
    error.value = err.message || "Failed to blacklist student";
  }
}

async function markDriveComplete(id) {
  try {
    await fetchJson(`${apiBase}/api/admin/drives/${id}/complete`, {
      method: "POST",
      headers: getAuthHeaders(true),
    });
    await loadDashboard();
  } catch (err) {
    error.value = err.message || "Failed to mark drive complete";
  }
}

function viewDriveDetails(drive) {
  selectedDrive.value = drive;
}

function viewApplication(application) {
  selectedApplication.value = application;
}

function viewResume(application) {
  const studentId = application.student?.id || application.student_id;

  if (!studentId) {
    error.value = "Resume not available";
    return;
  }

  const token = getToken();
  const url = `${apiBase}/api/admin/students/${studentId}/resume`;

  fetch(url, {
    method: "GET",
    headers: {
      Authorization: `Bearer ${token}`,
    },
  })
    .then(async (res) => {
      if (!res.ok) {
        let msg = "Resume not available";
        try {
          const data = await res.json();
          msg = data.message || msg;
        } catch {}
        throw new Error(msg);
      }
      return res.blob();
    })
    .then((blob) => {
      const fileUrl = window.URL.createObjectURL(blob);
      window.open(fileUrl, "_blank");
    })
    .catch((err) => {
      error.value = err.message || "Resume not available";
    });
}

async function downloadReport(filename) {
  const res = await fetch(`${apiBase}/api/admin/reports/download/${filename}`, {
    method: "GET",
    headers: getAuthHeaders(),
  });

  if (!res.ok) {
    let msg = "Download failed";
    try {
      const data = await res.json();
      msg = data.msg || data.message || JSON.stringify(data);
    } catch {
      msg = await res.text();
    }
    throw new Error(msg || "Download failed");
  }

  const blob = await res.blob();
  const url = window.URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = filename;
  document.body.appendChild(a);
  a.click();
  a.remove();
  window.URL.revokeObjectURL(url);
}

function clearPolling() {
  if (pollInterval) {
    clearInterval(pollInterval);
    pollInterval = null;
  }
}

async function generateAndDownloadReport() {
  reportLoading.value = true;
  reportMessage.value = "Starting report generation...";
  reportButtonText.value = "Checking status...";
  error.value = "";
  clearPolling();

  try {
    const data = await fetchJson(`${apiBase}/api/admin/reports/generate`, {
      method: "POST",
      headers: getAuthHeaders(true),
    });

    const taskId = data.task_id;
    if (!taskId) throw new Error("No task_id returned from generate endpoint");

    reportMessage.value = `Report task created: ${taskId}. Checking status...`;

    pollInterval = setInterval(async () => {
      try {
        const status = await fetchJson(`${apiBase}/api/admin/reports/status/${taskId}`, {
          headers: getAuthHeaders(),
        });

        if (status.state === "PENDING") {
          reportMessage.value = "Report is still being generated...";
          return;
        }

        if (status.state === "STARTED") {
          reportMessage.value = "Report generation started...";
          return;
        }

        if (status.state === "SUCCESS") {
          clearPolling();
          reportButtonText.value = "Downloading...";
          reportMessage.value = `Report ready: ${status.filename}. Downloading...`;
          await downloadReport(status.filename);
          reportMessage.value = `Downloaded ${status.filename} successfully.`;
          reportLoading.value = false;
          reportButtonText.value = "Generating...";
          return;
        }

        if (status.state === "FAILURE") {
          clearPolling();
          throw new Error(status.error || "Report generation failed");
        }
      } catch (err) {
        clearPolling();
        error.value = err.message || "Polling failed";
        reportLoading.value = false;
        reportButtonText.value = "Generating...";
      }
    }, 2000);
  } catch (err) {
    error.value = err.message || "Could not generate report";
    reportLoading.value = false;
    reportButtonText.value = "Generating...";
  }
}

onMounted(() => {
  loadDashboard();
});

onBeforeUnmount(() => {
  clearPolling();
});
</script>

<style scoped>
.admin-dashboard {
  max-width: 1100px;
  margin: 0 auto;
  padding: 24px;
  background: #f7f9fc;
  min-height: 100vh;
  color: #1f2937;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 16px;
  margin-bottom: 20px;
  flex-wrap: wrap;
}

.page-header h1 {
  margin: 0;
  font-size: 34px;
  font-weight: 700;
}

.subtitle {
  margin-top: 6px;
  color: #64748b;
}

.header-actions {
  display: flex;
  align-items: center;
  gap: 10px;
  flex-wrap: wrap;
}

.search-input {
  min-width: 220px;
  border: 1px solid #cbd5e1;
  background: white;
  border-radius: 10px;
  padding: 10px 12px;
  outline: none;
}

.search-btn,
.report-btn,
.success-btn,
.reject-btn,
.info-btn,
.danger-btn {
  border: none;
  border-radius: 10px;
  padding: 10px 14px;
  cursor: pointer;
  font-weight: 600;
}

.search-btn,
.info-btn {
  background: #dbeafe;
  color: #1d4ed8;
}

.report-btn {
  background: #0f766e;
  color: white;
}

.success-btn {
  background: #dcfce7;
  color: #15803d;
}

.reject-btn {
  background: #fee2e2;
  color: #b91c1c;
}

.danger-btn {
  background: #fee2e2;
  color: #dc2626;
}

.report-btn:disabled {
  opacity: 0.7;
  cursor: not-allowed;
}

.report-message {
  margin-bottom: 14px;
  color: #0f766e;
  font-weight: 600;
}

.error-text {
  margin-bottom: 14px;
  color: #b91c1c;
  font-weight: 600;
}

.section-card {
  background: white;
  border: 1px solid #e2e8f0;
  border-radius: 16px;
  padding: 18px;
  margin-bottom: 18px;
  box-shadow: 0 10px 25px rgba(15, 23, 42, 0.05);
}

.section-title {
  font-size: 24px;
  font-weight: 700;
  margin-bottom: 14px;
}

.list-box {
  border: 2px solid #e5e7eb;
  border-radius: 12px;
  overflow: hidden;
}

.list-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 16px;
  padding: 14px 16px;
  border-bottom: 1px solid #e5e7eb;
}

.list-row:last-child {
  border-bottom: none;
}

.list-main {
  min-width: 0;
}

.list-name {
  font-weight: 700;
  font-size: 16px;
}

.list-sub {
  margin-top: 4px;
  color: #64748b;
  font-size: 14px;
}

.row-actions {
  display: flex;
  gap: 10px;
  flex-wrap: wrap;
  align-items: center;
}

.status-tag {
  padding: 6px 10px;
  border-radius: 999px;
  font-size: 12px;
  font-weight: 700;
  text-transform: capitalize;
}

.status-approved {
  background: #dcfce7;
  color: #15803d;
}

.status-pending {
  background: #fef3c7;
  color: #a16207;
}

.status-rejected {
  background: #fee2e2;
  color: #b91c1c;
}

.status-default {
  background: #e2e8f0;
  color: #475569;
}

.empty-box {
  padding: 18px;
  border: 2px dashed #cbd5e1;
  border-radius: 12px;
  color: #64748b;
  background: #f8fafc;
}

.table-wrap {
  overflow-x: auto;
}

.dashboard-table {
  width: 100%;
  border-collapse: collapse;
}

.dashboard-table th,
.dashboard-table td {
  text-align: left;
  padding: 12px 10px;
  border-bottom: 1px solid #e5e7eb;
  vertical-align: top;
}

.dashboard-table th {
  font-weight: 700;
  color: #475569;
}

.table-actions {
  display: flex;
  gap: 10px;
  flex-wrap: wrap;
}

.modal-overlay {
  position: fixed;
  inset: 0;
  background: rgba(15, 23, 42, 0.45);
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 20px;
}

.modal-card {
  background: white;
  border-radius: 18px;
  padding: 24px;
  width: 100%;
  max-width: 520px;
  box-shadow: 0 20px 50px rgba(15, 23, 42, 0.18);
}

.modal-card h2 {
  margin-top: 0;
  margin-bottom: 16px;
}

.modal-card p {
  margin: 10px 0;
  line-height: 1.5;
}

.modal-actions {
  display: flex;
  gap: 12px;
  margin-top: 18px;
  flex-wrap: wrap;
}

@media (max-width: 768px) {
  .admin-dashboard {
    padding: 16px;
  }

  .page-header h1 {
    font-size: 28px;
  }

  .list-row {
    flex-direction: column;
    align-items: flex-start;
  }
}
</style>