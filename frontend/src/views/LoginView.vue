<template>
  <div class="row justify-content-center">
    <div class="col-md-6">
      <div class="card shadow-sm">
        <div class="card-body">
          <h3 class="card-title mb-3">Login</h3>

          <div v-if="error" class="alert alert-danger">{{ error }}</div>

          <form @submit.prevent="loginUser">
            <div class="mb-3">
              <label class="form-label">Email</label>
              <input v-model="form.email" type="email" class="form-control" required />
            </div>

            <div class="mb-3">
              <label class="form-label">Password</label>
              <input v-model="form.password" type="password" class="form-control" required />
            </div>

            <button class="btn btn-primary w-100" type="submit">Login</button>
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

const emit = defineEmits(['auth-changed'])
const router = useRouter()

const form = reactive({
  email: '',
  password: ''
})

const error = ref('')

const loginUser = async () => {
  error.value = ''

  try {
    const response = await api.post('/auth/login', form)
    const { access_token, user } = response.data

    localStorage.setItem('token', access_token)
    localStorage.setItem('user', JSON.stringify(user))
    emit('auth-changed')

    if (user.role === 'admin') {
      router.push('/admin')
    } else if (user.role === 'company') {
      router.push('/company')
    } else {
      router.push('/student')
    }
  } catch (err) {
    error.value = err.response?.data?.message || 'Login failed'
  }
}
</script>