<template>
  <div>
    <h2 class="mb-4">Company Dashboard</h2>

    <div v-if="message" class="alert alert-success">{{ message }}</div>
    <div v-if="error" class="alert alert-danger">{{ error }}</div>

    <div class="card shadow-sm mb-4">
      <div class="card-body">
        <h4 class="mb-3">Company Profile</h4>

        <form @submit.prevent="saveProfile">
          <div class="mb-3">
            <label class="form-label">Company Name</label>
            <input v-model="profile.company_name" type="text" class="form-control" />
          </div>

          <div class="mb-3">
            <label class="form-label">HR Name</label>
            <input v-model="profile.hr_name" type="text" class="form-control" />
          </div>

          <div class="mb-3">
            <label class="form-label">Website</label>
            <input v-model="profile.website" type="text" class="form-control" />
          </div>

          <div class="mb-3">
            <label class="form-label">Description</label>
            <textarea v-model="profile.description" class="form-control" rows="4"></textarea>
          </div>

          <button class="btn btn-primary" type="submit">Save Company Profile</button>
        </form>

        <div v-if="approvalStatus" class="mt-3">
          <span class="badge bg-warning text-dark">Approval Status: {{ approvalStatus }}</span>
        </div>
      </div>
    </div>

    <div class="card shadow-sm mb-4">
      <div class="card-body">
        <h4 class="mb-3">Create Placement Drive</h4>

        <form @submit.prevent="createDrive">
          <div class="mb-3">
            <label class="form-label">Job Title</label>
            <input v-model="driveForm.job_title" type="text" class="form-control" />
          </div>

          <div class="mb-3">
            <label class="form-label">Job Description</label>
            <textarea v-model="driveForm.job_description" class="form-control" rows="4"></textarea>
          </div>

          <div class="mb-3">
            <label class="form-label">Branch Criteria</label>
            <input v-model="driveForm.branch_criteria" type="text" class="form-control" />
          </div>

          <div class="mb-3">
            <label class="form-label">Minimum CGPA</label>
            <input v-model="driveForm.min_cgpa" type="number" step="0.01" class="form-control" />
          </div>

          <div class="mb-3">
            <label class="form-label">Passing Year</label>
            <input v-model="driveForm.passing_year" type="number" class="form-control" />
          </div>

          <div class="mb-3">
            <label class="form-label">Salary</label>
            <input v-model="driveForm.salary" type="text" class="form-control" />
          </div>

          <div class="mb-3">
            <label class="form-label">Location</label>
            <input v-model="driveForm.location" type="text" class="form-control" />
          </div>

          <div class="mb-3">
            <label class="form-label">Application Deadline</label>
            <input v-model="driveForm.application_deadline" type="date" class="form-control" />
          </div>

          <button class="btn btn-success" type="submit">Create Drive</button>
        </form>
      </div>
    </div>

    <div class="card shadow-sm mb-4">
      <div class="card-body">
        <h4 class="mb-3">My Drives</h4>

        <div v-if="drives.length === 0" class="text-muted">No drives created yet.</div>

        <table v-else class="table table-bordered">
          <thead>
            <tr>
              <th>ID</th>
              <th>Job Title</th>
              <th>Status</th>
              <th>Deadline</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="drive in drives" :key="drive.id">
              <td>{{ drive.id }}</td>
              <td>{{ drive.job_title }}</td>
              <td>{{ drive.status }}</td>
              <td>{{ drive.application_deadline }}</td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <div class="card shadow-sm">
      <div class="card-body">
        <h4 class="mb-3">Applications For My Drives</h4>

        <div v-if="applications.length === 0" class="text-muted">No applications found.</div>

        <table v-else class="table table-bordered">
          <thead>
            <tr>
              <th>ID</th>
              <th>Student</th>
              <th>Email</th>
              <th>Drive</th>
              <th>Status</th>
              <th>Remarks</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="application in applications" :key="application.id">
              <td>{{ application.id }}</td>
              <td>{{ application.student?.full_name }}</td>
              <td>{{ application.student?.email }}</td>
              <td>{{ application.drive?.job_title }}</td>
              <td>{{ application.status }}</td>
              <td style="min-width: 220px;">
                <input
                  v-model="application.remarks"
                  class="form-control form-control-sm"
                  placeholder="Optional remarks"
                />
              </td>
              <td style="min-width: 280px;">
                <div class="d-flex gap-2 flex-wrap">
                  <button
                    class="btn btn-sm btn-outline-secondary"
                    @click="viewStudentProfile(application)"
                  >
                    View Profile
                  </button>
                  <button
                    class="btn btn-sm btn-warning"
                    @click="updateStatus(application, 'shortlisted')"
                  >
                    Shortlist
                  </button>
                  <button
                    class="btn btn-sm btn-success"
                    @click="updateStatus(application, 'selected')"
                  >
                    Select
                  </button>
                  <button
                    class="btn btn-sm btn-danger"
                    @click="updateStatus(application, 'rejected')"
                  >
                    Reject
                  </button>
                </div>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <div
      v-if="selectedApplication"
      class="modal fade show"
      style="display: block; background: rgba(0,0,0,0.5);"
      tabindex="-1"
      @click.self="selectedApplication = null"
    >
      <div class="modal-dialog modal-lg modal-dialog-centered">
        <div class="modal-content">
          <div class="modal-header">
            <h5 class="modal-title">
              {{ selectedApplication.student?.full_name || 'Student Profile' }}
            </h5>
            <button type="button" class="btn-close" @click="selectedApplication = null"></button>
          </div>
          <div class="modal-body">
            <p><strong>Name:</strong> {{ selectedApplication.student?.full_name || 'N/A' }}</p>
            <p><strong>Email:</strong> {{ selectedApplication.student?.email || 'N/A' }}</p>
            <p><strong>Branch:</strong> {{ selectedApplication.student_profile?.branch || 'Not specified' }}</p>
            <p><strong>CGPA:</strong> {{ selectedApplication.student_profile?.cgpa ?? 'Not specified' }}</p>
            <p><strong>Passing Year:</strong> {{ selectedApplication.student_profile?.passing_year || 'Not specified' }}</p>
            <p><strong>Phone:</strong> {{ selectedApplication.student_profile?.phone || 'Not specified' }}</p>
            <p><strong>Skills:</strong> {{ selectedApplication.student_profile?.skills || 'Not specified' }}</p>
            <p><strong>Applied Drive:</strong> {{ selectedApplication.drive?.job_title || 'N/A' }}</p>
            <p><strong>Application Status:</strong> {{ selectedApplication.status }}</p>
            <p><strong>Remarks:</strong> {{ selectedApplication.remarks || '—' }}</p>
          </div>
          <div class="modal-footer">
            <button
              type="button"
              class="btn btn-outline-secondary"
              @click="viewResume(selectedApplication)"
            >
              View Resume
            </button>
            <button
              type="button"
              class="btn btn-secondary"
              @click="selectedApplication = null"
            >
              Close
            </button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { reactive, ref, onMounted } from 'vue'
import api from '../api'

const profile = reactive({
  company_name: '',
  hr_name: '',
  website: '',
  description: ''
})

const driveForm = reactive({
  job_title: '',
  job_description: '',
  branch_criteria: '',
  min_cgpa: '',
  passing_year: '',
  application_deadline: '',
  salary: '',
  location: ''
})

const approvalStatus = ref('')
const drives = ref([])
const applications = ref([])
const message = ref('')
const error = ref('')
const selectedApplication = ref(null)

const clearAlerts = () => {
  message.value = ''
  error.value = ''
}

const loadProfile = async () => {
  try {
    const response = await api.get('/company/profile')
    const data = response.data.profile
    if (data) {
      profile.company_name = data.company_name || ''
      profile.hr_name = data.hr_name || ''
      profile.website = data.website || ''
      profile.description = data.description || ''
      approvalStatus.value = data.approval_status || ''
    }
  } catch (err) {
    error.value = err.response?.data?.message || 'Failed to load company profile'
  }
}

const saveProfile = async () => {
  clearAlerts()

  try {
    const response = await api.post('/company/profile', profile)
    message.value = response.data.message
    approvalStatus.value = response.data.profile.approval_status
  } catch (err) {
    error.value = err.response?.data?.message || 'Failed to save profile'
  }
}

const loadDrives = async () => {
  try {
    const response = await api.get('/company/drives')
    drives.value = response.data.drives || []
  } catch (err) {
    error.value = err.response?.data?.message || 'Failed to load drives'
  }
}

const createDrive = async () => {
  clearAlerts()

  try {
    const response = await api.post('/company/drives', driveForm)
    message.value = response.data.message

    driveForm.job_title = ''
    driveForm.job_description = ''
    driveForm.branch_criteria = ''
    driveForm.min_cgpa = ''
    driveForm.passing_year = ''
    driveForm.application_deadline = ''
    driveForm.salary = ''
    driveForm.location = ''

    await loadDrives()
  } catch (err) {
    error.value = err.response?.data?.message || 'Failed to create drive'
  }
}

const loadApplications = async () => {
  try {
    const response = await api.get('/company/applications')
    applications.value = response.data.applications || []
  } catch (err) {
    error.value = err.response?.data?.message || 'Failed to load applications'
  }
}

const updateStatus = async (application, status) => {
  clearAlerts()

  try {
    const response = await api.post(`/company/applications/${application.id}/status`, {
      status,
      remarks: application.remarks || ''
    })
    message.value = response.data.message
    await loadApplications()
  } catch (err) {
    error.value = err.response?.data?.message || 'Failed to update application status'
  }
}

const viewStudentProfile = (application) => {
  selectedApplication.value = application
}

const viewResume = async (application) => {
  clearAlerts()

  const studentId = application.student?.id || application.student_id
  if (!studentId) {
    error.value = 'Resume not available'
    return
  }

  try {
    const token =
      localStorage.getItem('token') ||
      localStorage.getItem('access_token') ||
      ''

    const res = await fetch(
      `http://127.0.0.1:5001/api/company/students/${studentId}/resume`,
      {
        method: 'GET',
        headers: {
          Authorization: `Bearer ${token}`
        }
      }
    )

    if (!res.ok) {
      let msg = 'Resume not available'
      try {
        const data = await res.json()
        msg = data.message || msg
      } catch {}
      throw new Error(msg)
    }

    const blob = await res.blob()
    const fileUrl = window.URL.createObjectURL(blob)
    window.open(fileUrl, '_blank')
  } catch (err) {
    error.value = err.message || 'Resume not available'
  }
}

onMounted(() => {
  loadProfile()
  loadDrives()
  loadApplications()
})
</script>