<template>
  <div class="row justify-content-center">
    <div class="col-md-7">
      <div class="card shadow-sm">
        <div class="card-body">
          <h3 class="card-title mb-3">Company Registration</h3>

          <div v-if="message" class="alert alert-success">{{ message }}</div>
          <div v-if="error" class="alert alert-danger">{{ error }}</div>

          <form @submit.prevent="registerCompany">
            <div class="mb-3">
              <label class="form-label">Company Name</label>
              <input v-model="form.full_name" type="text" class="form-control" required />
            </div>

            <div class="mb-3">
              <label class="form-label">HR Email</label>
              <input v-model="form.email" type="email" class="form-control" required />
            </div>

            <div class="mb-3">
              <label class="form-label">Password</label>
              <input v-model="form.password" type="password" class="form-control" required />
            </div>

            <button class="btn btn-warning w-100" type="submit">Register as Company</button>
          </form>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import api from '../api'

const router = useRouter()

const form = reactive({
  full_name: '',
  email: '',
  password: ''
})

const message = ref('')
const error = ref('')

const registerCompany = async () => {
  message.value = ''
  error.value = ''

  try {
    const response = await api.post('/auth/register/company', form)
    message.value = response.data.message
    setTimeout(() => router.push('/login'), 1000)
  } catch (err) {
    error.value = err.response?.data?.message || 'Registration failed'
  }
}
</script>