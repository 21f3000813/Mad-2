<template>
  <div class="register-container">
    <div class="register-card">
      <div class="register-header">
        <h2 class="text-center mb-4">
          <i class="fas fa-user-plus me-2"></i>
          Create Account
        </h2>
        <p class="text-center text-muted">Join our parking management system</p>
      </div>

      <form @submit.prevent="handleRegister" class="register-form">
        <div class="mb-3">
          <label for="fullName" class="form-label">
            <i class="fas fa-user me-2"></i>Full Name
          </label>
          <input
            type="text"
            class="form-control"
            id="fullName"
            v-model="formData.fullName"
            placeholder="Enter your full name"
            required
          />
        </div>

        <div class="mb-3">
          <label for="username" class="form-label">
            <i class="fas fa-at me-2"></i>Username
          </label>
          <input
            type="text"
            class="form-control"
            id="username"
            v-model="formData.username"
            placeholder="Choose a username"
            required
          />
        </div>

        <div class="mb-3">
          <label for="email" class="form-label">
            <i class="fas fa-envelope me-2"></i>Email Address
          </label>
          <input
            type="email"
            class="form-control"
            id="email"
            v-model="formData.email"
            placeholder="Enter your email"
            required
          />
        </div>

        <div class="mb-3">
          <label for="phone" class="form-label">
            <i class="fas fa-phone me-2"></i>Phone Number
          </label>
          <input
            type="tel"
            class="form-control"
            id="phone"
            v-model="formData.phone"
            placeholder="Enter your phone number"
            required
          />
        </div>

        <div class="mb-3">
          <label for="password" class="form-label">
            <i class="fas fa-lock me-2"></i>Password
          </label>
          <input
            type="password"
            class="form-control"
            id="password"
            v-model="formData.password"
            placeholder="Create a password"
            required
          />
        </div>

        <div class="mb-4">
          <label for="confirmPassword" class="form-label">
            <i class="fas fa-lock me-2"></i>Confirm Password
          </label>
          <input
            type="password"
            class="form-control"
            id="confirmPassword"
            v-model="formData.confirmPassword"
            placeholder="Confirm your password"
            required
          />
        </div>

        <div class="alert alert-danger" v-if="error" role="alert">
          <i class="fas fa-exclamation-triangle me-2"></i>
          {{ error }}
        </div>

        <div class="alert alert-success" v-if="success" role="alert">
          <i class="fas fa-check-circle me-2"></i>
          {{ success }}
        </div>

        <button
          type="submit"
          class="btn btn-primary w-100 mb-3"
          :disabled="loading"
        >
          <span v-if="loading" class="spinner-border spinner-border-sm me-2"></span>
          <i v-else class="fas fa-user-plus me-2"></i>
          {{ loading ? 'Creating Account...' : 'Create Account' }}
        </button>

        <div class="text-center">
          <p class="text-muted">
            Already have an account?
            <router-link to="/login" class="text-decoration-none">
              Sign in here
            </router-link>
          </p>
        </div>
      </form>
    </div>
  </div>
</template>

<script>
import { mapActions } from 'vuex'

export default {
  name: 'Register',
  data() {
    return {
      formData: {
        fullName: '',
        username: '',
        email: '',
        phone: '',
        password: '',
        confirmPassword: ''
      },
      loading: false,
      error: '',
      success: ''
    }
  },
  methods: {
    ...mapActions('auth', ['register']),
    async handleRegister() {
      this.error = ''
      this.success = ''

      // Validation
      if (this.formData.password !== this.formData.confirmPassword) {
        this.error = 'Passwords do not match'
        return
      }

      if (this.formData.password.length < 6) {
        this.error = 'Password must be at least 6 characters long'
        return
      }

      this.loading = true

      try {
        const userData = {
          full_name: this.formData.fullName,
          username: this.formData.username,
          email: this.formData.email,
          phone: this.formData.phone,
          password: this.formData.password
        }

        await this.register(userData)
        this.success = 'Account created successfully! Redirecting to login...'
        
        setTimeout(() => {
          this.$router.push('/login')
        }, 2000)

      } catch (error) {
        this.error = error.message || 'Registration failed. Please try again.'
      } finally {
        this.loading = false
      }
    }
  }
}
</script>

<style scoped>
.register-container {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  padding: 20px;
}

.register-card {
  background: white;
  border-radius: 15px;
  padding: 40px;
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.1);
  width: 100%;
  max-width: 500px;
  animation: slideUp 0.6s ease-out;
}

@keyframes slideUp {
  from {
    opacity: 0;
    transform: translateY(30px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.register-header h2 {
  color: #2c3e50;
  font-weight: 600;
  margin-bottom: 10px;
}

.form-label {
  font-weight: 500;
  color: #495057;
  margin-bottom: 8px;
}

.form-control {
  border: 2px solid #e9ecef;
  border-radius: 8px;
  padding: 12px 15px;
  font-size: 16px;
  transition: all 0.3s ease;
}

.form-control:focus {
  border-color: #667eea;
  box-shadow: 0 0 0 0.2rem rgba(102, 126, 234, 0.25);
}

.btn-primary {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border: none;
  border-radius: 8px;
  padding: 12px 24px;
  font-size: 16px;
  font-weight: 500;
  transition: all 0.3s ease;
}

.btn-primary:hover {
  transform: translateY(-2px);
  box-shadow: 0 8px 25px rgba(102, 126, 234, 0.3);
}

.btn-primary:disabled {
  opacity: 0.7;
  transform: none;
}

.alert {
  border: none;
  border-radius: 8px;
  padding: 12px 16px;
}

.alert-danger {
  background-color: #f8d7da;
  color: #721c24;
}

.alert-success {
  background-color: #d4edda;
  color: #155724;
}

@media (max-width: 576px) {
  .register-card {
    margin: 10px;
    padding: 30px 25px;
  }
}
</style>
