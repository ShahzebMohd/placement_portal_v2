<template>
  <div>
    <nav class="navbar navbar-expand-lg navbar-dark bg-dark px-3">
      <router-link class="navbar-brand" to="/">Placement Portal</router-link>

      <div class="navbar-nav ms-auto d-flex flex-row align-items-center gap-3">
        <template v-if="user">
          <span class="text-white small">
            {{ user.full_name }} ({{ user.role }})
          </span>
          <button class="btn btn-sm btn-outline-light" @click="logout">Logout</button>
        </template>

        <template v-else>
          <router-link class="nav-link" to="/login">Login</router-link>
          <router-link class="nav-link" to="/register-student">Student Register</router-link>
          <router-link class="nav-link" to="/register-company">Company Register</router-link>
        </template>
      </div>
    </nav>

    <div class="container py-4">
      <router-view @auth-changed="loadUser" />
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'

const router = useRouter()
const user = ref(null)

const loadUser = () => {
  const storedUser = localStorage.getItem('user')
  user.value = storedUser ? JSON.parse(storedUser) : null
}

const logout = () => {
  localStorage.removeItem('token')
  localStorage.removeItem('user')
  user.value = null
  router.push('/login')
}

onMounted(() => {
  loadUser()
})
</script>