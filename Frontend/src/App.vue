<template>
  <div id="app">
    <!-- Global Loading Spinner -->
    <div v-if="loading" class="global-loading">
      <div class="loading-spinner">
        <div class="spinner-border text-primary" role="status">
          <span class="visually-hidden">Loading...</span>
        </div>
        <p class="mt-3">Loading...</p>
      </div>
    </div>

    <!-- Global Alert Messages -->
    <div class="position-fixed top-0 end-0 p-3" style="z-index: 9999;">
      <!-- Success Alert -->
      <div 
        v-if="success" 
        class="alert alert-success alert-dismissible fade show" 
        role="alert"
      >
        <i class="fas fa-check-circle me-2"></i>
        {{ success }}
        <button 
          type="button" 
          class="btn-close" 
          @click="clearMessages"
          aria-label="Close"
        ></button>
      </div>

      <!-- Error Alert -->
      <div 
        v-if="error" 
        class="alert alert-danger alert-dismissible fade show" 
        role="alert"
      >
        <i class="fas fa-exclamation-circle me-2"></i>
        {{ error }}
        <button 
          type="button" 
          class="btn-close" 
          @click="clearMessages"
          aria-label="Close"
        ></button>
      </div>
    </div>

    <!-- Navigation -->
    <nav v-if="isAuthenticated" class="navbar navbar-expand-lg navbar-light">
      <div class="container-fluid main-container">
        <router-link class="navbar-brand" to="/">
          <i class="fas fa-car me-2"></i>
          Vehicle Parking V2
        </router-link>

        <button 
          class="navbar-toggler" 
          type="button" 
          data-bs-toggle="collapse" 
          data-bs-target="#navbarNav"
        >
          <span class="navbar-toggler-icon"></span>
        </button>

        <div class="collapse navbar-collapse" id="navbarNav">
          <ul class="navbar-nav ms-auto">
            <!-- Admin Navigation -->
            <template v-if="isAdmin">
              <li class="nav-item">
                <router-link class="nav-link" to="/admin">
                  <i class="fas fa-tachometer-alt me-1"></i>
                  Dashboard
                </router-link>
              </li>
              <li class="nav-item">
                <router-link class="nav-link" to="/admin/lots">
                  <i class="fas fa-parking me-1"></i>
                  Manage Lots
                </router-link>
              </li>
            </template>

            <!-- User Navigation -->
            <template v-if="isUser">
              <li class="nav-item">
                <router-link class="nav-link" to="/dashboard">
                  <i class="fas fa-tachometer-alt me-1"></i>
                  Dashboard
                </router-link>
              </li>
              <li class="nav-item">
                <router-link class="nav-link" to="/booking">
                  <i class="fas fa-calendar-plus me-1"></i>
                  Book Parking
                </router-link>
              </li>
            </template>

            <!-- User Profile Dropdown -->
            <li class="nav-item dropdown">
              <a 
                class="nav-link dropdown-toggle" 
                href="#" 
                id="navbarDropdown" 
                role="button" 
                data-bs-toggle="dropdown"
              >
                <i class="fas fa-user-circle me-1"></i>
                {{ user?.full_name || user?.username }}
              </a>
              <ul class="dropdown-menu">
                <li>
                  <a class="dropdown-item" href="#" @click="showProfile">
                    <i class="fas fa-user me-2"></i>
                    Profile
                  </a>
                </li>
                <li>
                  <a class="dropdown-item" href="#" @click="showChangePassword">
                    <i class="fas fa-key me-2"></i>
                    Change Password
                  </a>
                </li>
                <li><hr class="dropdown-divider"></li>
                <li>
                  <a class="dropdown-item" href="#" @click="handleLogout">
                    <i class="fas fa-sign-out-alt me-2"></i>
                    Logout
                  </a>
                </li>
              </ul>
            </li>
          </ul>
        </div>
      </div>
    </nav>

    <!-- Main Content -->
    <main class="main-content">
      <div class="main-container">
        <router-view />
      </div>
    </main>

    <!-- Profile Modal -->
    <div 
      class="modal fade" 
      id="profileModal" 
      tabindex="-1" 
      aria-labelledby="profileModalLabel" 
      aria-hidden="true"
    >
      <div class="modal-dialog">
        <div class="modal-content">
          <div class="modal-header">
            <h5 class="modal-title" id="profileModalLabel">
              <i class="fas fa-user me-2"></i>
              Edit Profile
            </h5>
            <button 
              type="button" 
              class="btn-close" 
              data-bs-dismiss="modal"
              aria-label="Close"
            ></button>
          </div>
          <div class="modal-body">
            <form @submit.prevent="updateProfile">
              <div class="mb-3">
                <label for="fullName" class="form-label">Full Name</label>
                <input 
                  type="text" 
                  class="form-control" 
                  id="fullName"
                  v-model="profileForm.full_name"
                  required
                >
              </div>
              <div class="mb-3">
                <label for="email" class="form-label">Email</label>
                <input 
                  type="email" 
                  class="form-control" 
                  id="email"
                  v-model="profileForm.email"
                  required
                >
              </div>
              <div class="mb-3">
                <label for="phone" class="form-label">Phone</label>
                <input 
                  type="tel" 
                  class="form-control" 
                  id="phone"
                  v-model="profileForm.phone"
                  required
                >
              </div>
              <div class="d-flex justify-content-end gap-2">
                <button 
                  type="button" 
                  class="btn btn-secondary" 
                  data-bs-dismiss="modal"
                >
                  Cancel
                </button>
                <button type="submit" class="btn btn-primary">
                  <span v-if="loading" class="spinner me-2"></span>
                  Update Profile
                </button>
              </div>
            </form>
          </div>
        </div>
      </div>
    </div>

    <!-- Change Password Modal -->
    <div 
      class="modal fade" 
      id="passwordModal" 
      tabindex="-1" 
      aria-labelledby="passwordModalLabel" 
      aria-hidden="true"
    >
      <div class="modal-dialog">
        <div class="modal-content">
          <div class="modal-header">
            <h5 class="modal-title" id="passwordModalLabel">
              <i class="fas fa-key me-2"></i>
              Change Password
            </h5>
            <button 
              type="button" 
              class="btn-close" 
              data-bs-dismiss="modal"
              aria-label="Close"
            ></button>
          </div>
          <div class="modal-body">
            <form @submit.prevent="changePassword">
              <div class="mb-3">
                <label for="currentPassword" class="form-label">Current Password</label>
                <input 
                  type="password" 
                  class="form-control" 
                  id="currentPassword"
                  v-model="passwordForm.current_password"
                  required
                >
              </div>
              <div class="mb-3">
                <label for="newPassword" class="form-label">New Password</label>
                <input 
                  type="password" 
                  class="form-control" 
                  id="newPassword"
                  v-model="passwordForm.new_password"
                  required
                  minlength="6"
                >
              </div>
              <div class="mb-3">
                <label for="confirmPassword" class="form-label">Confirm New Password</label>
                <input 
                  type="password" 
                  class="form-control" 
                  id="confirmPassword"
                  v-model="passwordForm.confirm_password"
                  required
                  minlength="6"
                >
              </div>
              <div class="d-flex justify-content-end gap-2">
                <button 
                  type="button" 
                  class="btn btn-secondary" 
                  data-bs-dismiss="modal"
                >
                  Cancel
                </button>
                <button type="submit" class="btn btn-primary">
                  <span v-if="loading" class="spinner me-2"></span>
                  Change Password
                </button>
              </div>
            </form>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { mapGetters, mapActions } from 'vuex'

export default {
  name: 'App',
  
  data() {
    return {
      profileForm: {
        full_name: '',
        email: '',
        phone: ''
      },
      passwordForm: {
        current_password: '',
        new_password: '',
        confirm_password: ''
      }
    }
  },
  
  computed: {
    ...mapGetters(['loading', 'error', 'success']),
    ...mapGetters('auth', ['user', 'isAuthenticated', 'isAdmin', 'isUser'])
  },
  
  methods: {
    ...mapActions(['clearMessages']),
    ...mapActions('auth', ['verifyToken', 'updateProfile', 'changePassword', 'logout']),
    
    showProfile() {
      // Pre-fill form with current user data
      this.profileForm = {
        full_name: this.user.full_name,
        email: this.user.email,
        phone: this.user.phone
      }
      
      // Show modal
      const modal = new bootstrap.Modal(document.getElementById('profileModal'))
      modal.show()
    },
    
    showChangePassword() {
      // Reset form
      this.passwordForm = {
        current_password: '',
        new_password: '',
        confirm_password: ''
      }
      
      // Show modal
      const modal = new bootstrap.Modal(document.getElementById('passwordModal'))
      modal.show()
    },
    
    async updateProfile() {
      const result = await this.updateProfile(this.profileForm)
      
      if (result.success) {
        // Close modal
        const modal = bootstrap.Modal.getInstance(document.getElementById('profileModal'))
        modal.hide()
      }
    },
    
    async changePassword() {
      if (this.passwordForm.new_password !== this.passwordForm.confirm_password) {
        this.$store.dispatch('setError', 'New passwords do not match')
        return
      }
      
      const result = await this.changePassword(this.passwordForm)
      
      if (result.success) {
        // Close modal
        const modal = bootstrap.Modal.getInstance(document.getElementById('passwordModal'))
        modal.hide()
        
        // Reset form
        this.passwordForm = {
          current_password: '',
          new_password: '',
          confirm_password: ''
        }
      }
    },
    
    async handleLogout() {
      this.logout()
      this.$router.push('/login')
    }
  },
  
  async created() {
    // Verify token on app start
    await this.verifyToken()
  }
}
</script>

<style scoped>
.global-loading {
  position: fixed;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background: rgba(255, 255, 255, 0.9);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 9999;
}

.loading-spinner {
  text-align: center;
}

.main-content {
  min-height: calc(100vh - 80px);
  padding: 2rem 0;
}

.navbar {
  box-shadow: 0 2px 10px rgba(0, 0, 0, 0.1);
}

@media (max-width: 768px) {
  .main-content {
    padding: 1rem 0;
  }
}
</style>
