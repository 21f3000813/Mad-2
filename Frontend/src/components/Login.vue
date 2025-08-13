<template>
  <div class="login-container">
    <div class="container-fluid h-100">
      <div class="row h-100">
        <!-- Left Side - Branding -->
        <div class="col-lg-6 d-none d-lg-flex branding-section">
          <div class="branding-content">
            <div class="brand-logo">
              <i class="fas fa-car-side"></i>
            </div>
            <h1 class="brand-title">Vehicle Parking App</h1>
            <h2 class="brand-subtitle">Version 2.0</h2>
            <p class="brand-description">
              Modern parking management solution with real-time availability, 
              smart booking system, and comprehensive analytics.
            </p>
            <div class="features">
              <div class="feature-item">
                <i class="fas fa-check-circle"></i>
                <span>Real-time parking availability</span>
              </div>
              <div class="feature-item">
                <i class="fas fa-check-circle"></i>
                <span>Smart reservation system</span>
              </div>
              <div class="feature-item">
                <i class="fas fa-check-circle"></i>
                <span>Comprehensive analytics</span>
              </div>
              <div class="feature-item">
                <i class="fas fa-check-circle"></i>
                <span>Multi-user access control</span>
              </div>
            </div>
          </div>
        </div>

        <!-- Right Side - Login Form -->
        <div class="col-lg-6 login-section">
          <div class="login-form-container">
            <div class="login-header">
              <h3 class="login-title">Welcome Back</h3>
              <p class="login-subtitle">Sign in to your account</p>
            </div>

            <form @submit.prevent="handleLogin" class="login-form">
              <div class="form-group">
                <label for="username" class="form-label">
                  <i class="fas fa-user me-2"></i>
                  Username or Email
                </label>
                <input
                  type="text"
                  id="username"
                  v-model="form.username"
                  class="form-control form-control-lg"
                  placeholder="Enter your username or email"
                  required
                  :disabled="loading"
                >
              </div>

              <div class="form-group">
                <label for="password" class="form-label">
                  <i class="fas fa-lock me-2"></i>
                  Password
                </label>
                <div class="password-input-container">
                  <input
                    :type="showPassword ? 'text' : 'password'"
                    id="password"
                    v-model="form.password"
                    class="form-control form-control-lg"
                    placeholder="Enter your password"
                    required
                    :disabled="loading"
                  >
                  <button
                    type="button"
                    class="password-toggle"
                    @click="showPassword = !showPassword"
                    :disabled="loading"
                  >
                    <i :class="showPassword ? 'fas fa-eye-slash' : 'fas fa-eye'"></i>
                  </button>
                </div>
              </div>

              <div class="form-options">
                <div class="form-check">
                  <input
                    class="form-check-input"
                    type="checkbox"
                    id="rememberMe"
                    v-model="form.rememberMe"
                    :disabled="loading"
                  >
                  <label class="form-check-label" for="rememberMe">
                    Remember me
                  </label>
                </div>
              </div>

              <button
                type="submit"
                class="btn btn-primary btn-lg w-100 login-btn"
                :disabled="loading"
              >
                <span v-if="loading" class="spinner me-2"></span>
                <i v-else class="fas fa-sign-in-alt me-2"></i>
                {{ loading ? 'Signing In...' : 'Sign In' }}
              </button>
            </form>

            <div class="login-footer">
              <p class="text-center">
                Don't have an account?
                <router-link to="/register" class="register-link">
                  Create Account
                </router-link>
              </p>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { mapActions, mapGetters } from 'vuex'

export default {
  name: 'Login',
  
  data() {
    return {
      form: {
        username: '',
        password: '',
        rememberMe: false
      },
      showPassword: false
    }
  },
  
  computed: {
    ...mapGetters(['loading'])
  },
  
  methods: {
    ...mapActions('auth', ['login']),
    
    async handleLogin() {
      const result = await this.login({
        username: this.form.username,
        password: this.form.password
      })
      
      if (result.success) {
        // Redirect based on user role
        if (result.user.role === 'admin') {
          this.$router.push('/admin')
        } else {
          this.$router.push('/dashboard')
        }
      }
    }
  }
}
</script>

<style scoped>
.login-container {
  min-height: 100vh;
  background: var(--primary-gradient);
}

.branding-section {
  background: rgba(255, 255, 255, 0.1);
  backdrop-filter: blur(10px);
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  position: relative;
  overflow: hidden;
}

.branding-section::before {
  content: '';
  position: absolute;
  top: -50%;
  left: -50%;
  width: 200%;
  height: 200%;
  background: url('data:image/svg+xml,<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><defs><pattern id="grain" width="100" height="100" patternUnits="userSpaceOnUse"><circle cx="25" cy="25" r="1" fill="white" opacity="0.1"/><circle cx="75" cy="75" r="1" fill="white" opacity="0.1"/><circle cx="50" cy="10" r="1" fill="white" opacity="0.1"/></pattern></defs><rect width="100" height="100" fill="url(%23grain)"/></svg>') repeat;
  opacity: 0.3;
  animation: float 20s ease-in-out infinite;
}

@keyframes float {
  0%, 100% { transform: translateY(0px) rotate(0deg); }
  50% { transform: translateY(-10px) rotate(2deg); }
}

.branding-content {
  text-align: center;
  z-index: 1;
  max-width: 500px;
  padding: 2rem;
}

.brand-logo {
  font-size: 5rem;
  margin-bottom: 1rem;
  opacity: 0.9;
}

.brand-title {
  font-size: 2.5rem;
  font-weight: 700;
  margin-bottom: 0.5rem;
  text-shadow: 2px 2px 4px rgba(0, 0, 0, 0.3);
}

.brand-subtitle {
  font-size: 1.25rem;
  font-weight: 300;
  margin-bottom: 1.5rem;
  opacity: 0.9;
}

.brand-description {
  font-size: 1.1rem;
  line-height: 1.6;
  margin-bottom: 2rem;
  opacity: 0.8;
}

.features {
  text-align: left;
}

.feature-item {
  display: flex;
  align-items: center;
  margin-bottom: 1rem;
  font-size: 1rem;
}

.feature-item i {
  color: #4ade80;
  margin-right: 0.75rem;
  width: 20px;
}

.login-section {
  background: white;
  display: flex;
  align-items: center;
  justify-content: center;
  min-height: 100vh;
}

.login-form-container {
  width: 100%;
  max-width: 450px;
  padding: 3rem 2rem;
}

.login-header {
  text-align: center;
  margin-bottom: 2.5rem;
}

.login-title {
  font-size: 2rem;
  font-weight: 700;
  color: var(--dark-color);
  margin-bottom: 0.5rem;
}

.login-subtitle {
  color: #6c757d;
  font-size: 1.1rem;
  margin-bottom: 0;
}

.login-form {
  margin-bottom: 2rem;
}

.form-group {
  margin-bottom: 1.5rem;
}

.form-label {
  font-weight: 600;
  color: var(--dark-color);
  margin-bottom: 0.5rem;
  display: block;
}

.form-control-lg {
  padding: 1rem 1.25rem;
  font-size: 1rem;
  border-radius: var(--border-radius);
  border: 2px solid #e2e8f0;
  transition: all 0.3s ease;
}

.form-control-lg:focus {
  border-color: var(--primary-color);
  box-shadow: 0 0 0 0.2rem rgba(102, 126, 234, 0.25);
}

.password-input-container {
  position: relative;
}

.password-toggle {
  position: absolute;
  right: 1rem;
  top: 50%;
  transform: translateY(-50%);
  background: none;
  border: none;
  color: #6c757d;
  cursor: pointer;
  padding: 0.5rem;
  transition: color 0.3s ease;
}

.password-toggle:hover {
  color: var(--primary-color);
}

.form-options {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 2rem;
}

.form-check-label {
  font-size: 0.95rem;
  color: #6c757d;
}

.login-btn {
  padding: 1rem 2rem;
  border-radius: var(--border-radius);
  font-weight: 600;
  font-size: 1.1rem;
  transition: all 0.3s ease;
  background: var(--primary-gradient);
  border: none;
}

.login-btn:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 8px 25px rgba(102, 126, 234, 0.4);
}

.login-btn:disabled {
  opacity: 0.7;
  cursor: not-allowed;
}

.login-footer {
  text-align: center;
  padding-top: 1.5rem;
  border-top: 1px solid #e2e8f0;
}

.register-link {
  color: var(--primary-color);
  text-decoration: none;
  font-weight: 600;
  transition: color 0.3s ease;
}

.register-link:hover {
  color: var(--secondary-color);
  text-decoration: underline;
}

/* Mobile Responsiveness */
@media (max-width: 991px) {
  .login-form-container {
    padding: 2rem 1.5rem;
  }
  
  .brand-title {
    font-size: 2rem;
  }
  
  .brand-logo {
    font-size: 4rem;
  }
}

@media (max-width: 576px) {
  .login-form-container {
    padding: 1.5rem 1rem;
  }
  
  .login-title {
    font-size: 1.75rem;
  }
  
  .form-control-lg {
    padding: 0.875rem 1rem;
  }
}
</style>
