<template>
  <div class="container py-4">
    <h2 class="mb-4">Student Dashboard</h2>

    <div v-if="message" class="alert alert-success">{{ message }}</div>
    <div v-if="error" class="alert alert-danger">{{ error }}</div>

    <div class="card shadow-sm mb-4">
      <div class="card-body">
        <h4 class="mb-3">Student Profile</h4>

        <form @submit.prevent="saveProfile">
          <div class="row">
            <div class="col-md-6 mb-3">
              <label class="form-label">Branch</label>
              <input v-model="profile.branch" type="text" class="form-control" />
            </div>

            <div class="col-md-6 mb-3">
              <label class="form-label">CGPA</label>
              <input v-model="profile.cgpa" type="number" step="0.01" class="form-control" />
            </div>

            <div class="col-md-6 mb-3">
              <label class="form-label">Passing Year</label>
              <input v-model="profile.passing_year" type="number" class="form-control" />
            </div>

            <div class="col-md-6 mb-3">
              <label class="form-label">Phone</label>
              <input v-model="profile.phone" type="text" class="form-control" />
            </div>

            <div class="col-12 mb-3">
              <label class="form-label">Skills</label>
              <textarea v-model="profile.skills" class="form-control" rows="3"></textarea>
            </div>
          </div>

          <button class="btn btn-primary" type="submit">Save Profile</button>
        </form>
      </div>
    </div>

    <div class="card shadow-sm mb-4">
      <div class="card-body">
        <h4 class="mb-3">Upload Resume</h4>

        <input
          class="form-control mb-3"
          type="file"
          @change="handleFileChange"
          accept=".pdf,.doc,.docx"
        />

        <button class="btn btn-success" @click="uploadResume">
          Upload Resume
        </button>

        <p v-if="resumePath" class="mt-3 text-success mb-0">
          Resume uploaded: {{ resumePath }}
        </p>
      </div>
    </div>

    <div class="card shadow-sm mb-4">
      <div class="card-body">
        <h4 class="mb-3">Eligible Drives</h4>

        <div v-if="drives.length === 0" class="text-muted">
          No eligible drives found.
        </div>

        <div v-else class="table-responsive">
          <table class="table table-bordered align-middle">
            <thead>
              <tr>
                <th>ID</th>
                <th>Job Title</th>
                <th>Branch</th>
                <th>Min CGPA</th>
                <th>Year</th>
                <th>Status</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="drive in drives" :key="drive.id">
                <td>{{ drive.id }}</td>
                <td>{{ drive.job_title }}</td>
                <td>{{ drive.branch_criteria }}</td>
                <td>{{ drive.min_cgpa }}</td>
                <td>{{ drive.passing_year }}</td>
                <td>{{ drive.status }}</td>
                <td class="d-flex gap-2">
                  <button
                    class="btn btn-sm btn-outline-secondary"
                    @click="viewDriveDetails(drive)"
                  >
                    View Details
                  </button>
                  <button
                    class="btn btn-sm btn-primary"
                    @click="applyToDrive(drive.id)"
                  >
                    Apply
                  </button>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>

    <div class="card shadow-sm">
      <div class="card-body">
        <div class="d-flex justify-content-between align-items-center mb-3">
          <h4 class="mb-0">My Applications</h4>

          <button
            class="btn btn-outline-success btn-sm"
            @click="downloadCsv"
            :disabled="isExporting"
          >
            {{ isExporting ? 'Exporting...' : 'Export CSV' }}
          </button>
        </div>

        <div v-if="applications.length === 0" class="text-muted">
          No applications yet.
        </div>

        <div v-else class="table-responsive">
          <table class="table table-bordered align-middle">
            <thead>
              <tr>
                <th>ID</th>
                <th>Job Title</th>
                <th>Status</th>
                <th>Remarks</th>
                <th>Date</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="application in applications" :key="application.id">
                <td>{{ application.id }}</td>
                <td>{{ application.drive?.job_title || '—' }}</td>
                <td>{{ application.status }}</td>
                <td>{{ application.remarks || '—' }}</td>
                <td>{{ formatDate(application.application_date) }}</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>

    <!-- Drive details modal -->
    <div
      v-if="selectedDrive"
      class="modal fade show"
      style="display: block; background: rgba(0,0,0,0.5);"
      tabindex="-1"
      @click.self="selectedDrive = null"
    >
      <div class="modal-dialog modal-lg modal-dialog-centered">
        <div class="modal-content">
          <div class="modal-header">
            <h5 class="modal-title">
              {{ selectedDrive.job_title || 'Drive Details' }}
            </h5>
            <button type="button" class="btn-close" @click="selectedDrive = null"></button>
          </div>
          <div class="modal-body">
            <p><strong>Job Title:</strong> {{ selectedDrive.job_title }}</p>
            <p><strong>Company:</strong>
              {{ selectedDrive.company?.full_name || selectedDrive.company_name || 'Unknown Company' }}
            </p>
            <p><strong>Description:</strong>
              {{ selectedDrive.job_description || 'No description provided' }}
            </p>
            <p><strong>Branch Criteria:</strong>
              {{ selectedDrive.branch_criteria || 'Not specified' }}
            </p>
            <p><strong>Minimum CGPA:</strong>
              {{ selectedDrive.min_cgpa ?? 'Not specified' }}
            </p>
            <p><strong>Passing Year:</strong>
              {{ selectedDrive.passing_year || 'Not specified' }}
            </p>
            <p><strong>Application Deadline:</strong>
              {{ selectedDrive.application_deadline || 'Not specified' }}
            </p>
            <p><strong>Salary:</strong>
              {{ selectedDrive.salary || 'Not specified' }}
            </p>
            <p><strong>Location:</strong>
              {{ selectedDrive.location || 'Not specified' }}
            </p>
            <p><strong>Status:</strong>
              {{ selectedDrive.status || 'Not specified' }}
            </p>
          </div>
          <div class="modal-footer">
            <button
              type="button"
              class="btn btn-secondary"
              @click="selectedDrive = null"
            >
              Close
            </button>
            <button
              type="button"
              class="btn btn-primary"
              @click="applyFromModal"
            >
              Apply for this Drive
            </button>
          </div>
        </div>
      </div>
    </div>
    <!-- End drive details modal -->
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import api from '../api'

const message = ref('')
const error = ref('')
const drives = ref([])
const applications = ref([])
const selectedFile = ref(null)
const resumePath = ref('')
const isExporting = ref(false)
const selectedDrive = ref(null) // NEW

const profile = reactive({
  branch: '',
  cgpa: '',
  passing_year: '',
  phone: '',
  skills: ''
})

const clearAlerts = () => {
  message.value = ''
  error.value = ''
}

const formatDate = (value) => {
  if (!value) return '—'
  try {
    return new Date(value).toLocaleString()
  } catch {
    return value
  }
}

const loadProfile = async () => {
  try {
    const response = await api.get('/student/profile')
    if (response.data.profile) {
      profile.branch = response.data.profile.branch || ''
      profile.cgpa = response.data.profile.cgpa || ''
      profile.passing_year = response.data.profile.passing_year || ''
      profile.phone = response.data.profile.phone || ''
      profile.skills = response.data.profile.skills || ''
      resumePath.value = response.data.profile.resume_path || ''
    }
  } catch (err) {
    error.value = err.response?.data?.message || 'Failed to load profile'
  }
}

const loadDrives = async () => {
  try {
    const response = await api.get('/student/drives')
    drives.value = response.data.drives || []
  } catch (err) {
    error.value = err.response?.data?.message || 'Failed to load drives'
  }
}

const loadApplications = async () => {
  try {
    const response = await api.get('/student/applications')
    applications.value = response.data.applications || []
  } catch (err) {
    error.value = err.response?.data?.message || 'Failed to load applications'
  }
}

const saveProfile = async () => {
  clearAlerts()
  try {
    const payload = {
      branch: profile.branch,
      cgpa: profile.cgpa,
      passing_year: profile.passing_year,
      phone: profile.phone,
      skills: profile.skills
    }

    const response = await api.post('/student/profile', payload)
    message.value = response.data.message || 'Profile saved successfully'
    await loadDrives()
  } catch (err) {
    error.value = err.response?.data?.message || 'Failed to save profile'
  }
}

const handleFileChange = (event) => {
  selectedFile.value = event.target.files[0]
}

const uploadResume = async () => {
  clearAlerts()

  if (!selectedFile.value) {
    error.value = 'Please select a resume file first'
    return
  }

  try {
    const formData = new FormData()
    formData.append('resume', selectedFile.value)

    const response = await api.post('/student/upload-resume', formData, {
      headers: {
        'Content-Type': 'multipart/form-data'
      }
    })

    resumePath.value = response.data.resume_path || ''
    message.value = response.data.message || 'Resume uploaded successfully'
  } catch (err) {
    error.value = err.response?.data?.message || 'Failed to upload resume'
  }
}

const applyToDrive = async (driveId) => {
  clearAlerts()
  try {
    const response = await api.post(`/student/apply/${driveId}`)
    message.value = response.data.message || 'Applied successfully'
    await loadDrives()
    await loadApplications()
  } catch (err) {
    error.value = err.response?.data?.message || 'Failed to apply'
  }
}

const viewDriveDetails = (drive) => {
  selectedDrive.value = drive
}

const applyFromModal = async () => {
  if (!selectedDrive.value) return
  await applyToDrive(selectedDrive.value.id)
  selectedDrive.value = null
}

const downloadCsv = async () => {
  clearAlerts()
  isExporting.value = true

  try {
    const startResponse = await api.post('/student/applications/export')
    const taskId = startResponse.data.task_id

    let attempts = 0
    const maxAttempts = 20
    let filename = null

    while (attempts < maxAttempts) {
      await new Promise((resolve) => setTimeout(resolve, 1000))

      const statusResponse = await api.get(`/student/applications/export-status/${taskId}`)
      const state = statusResponse.data.state

      if (state === 'SUCCESS') {
        filename = statusResponse.data.filename
        break
      }

      if (state === 'FAILURE') {
        throw new Error('Export failed in background task')
      }

      attempts += 1
    }

    if (!filename) {
      throw new Error('Export timed out. Please try again.')
    }

    const downloadResponse = await api.get(
      `/student/applications/export-download/${filename}`,
      {
        responseType: 'blob'
      }
    )

    const blob = new Blob([downloadResponse.data], {
      type: 'text/csv;charset=utf-8;'
    })

    const url = window.URL.createObjectURL(blob)
    const link = document.createElement('a')
    link.href = url
    link.setAttribute('download', filename)
    document.body.appendChild(link)
    link.click()
    document.body.removeChild(link)
    window.URL.revokeObjectURL(url)

    message.value = 'CSV exported successfully'
  } catch (err) {
    error.value = err.response?.data?.message || err.message || 'CSV export failed'
  } finally {
    isExporting.value = false
  }
}

onMounted(async () => {
  await loadProfile()
  await loadDrives()
  await loadApplications()
})
</script>