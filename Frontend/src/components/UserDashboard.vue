<template>
  <div class="user-dashboard" v-if="user">
    <!-- Header -->
    <header class="dashboard-header">
      <div class="container-fluid">
        <div class="row align-items-center">
          <div class="col-md-6">
            <h1 class="mb-0">
              <i class="fas fa-user me-2"></i>
              My Dashboard
            </h1>
            <p class="text-muted mb-0">Welcome back, {{ user?.full_name || 'User' }}</p>
          </div>
          <div class="col-md-6 text-end">
            <router-link to="/user/reservations" class="btn btn-outline-primary me-2">
              <i class="fas fa-list-alt me-2"></i>
              My Reservations
            </router-link>
            <button @click="logout" class="btn btn-outline-danger">
              <i class="fas fa-sign-out-alt me-2"></i>
              Logout
            </button>
          </div>
        </div>
      </div>
    </header>

    <!-- Quick Stats -->
    <div class="container-fluid mt-4">
      <div class="row g-4">
        <div class="col-xl-4 col-md-6">
          <div class="stat-card">
            <div class="stat-icon bg-primary">
              <i class="fas fa-calendar-check"></i>
            </div>
            <div class="stat-content">
              <h3 class="stat-number">{{ userStats.activeReservations }}</h3>
              <p class="stat-label">Active Reservations</p>
            </div>
          </div>
        </div>

        <div class="col-xl-4 col-md-6">
          <div class="stat-card">
            <div class="stat-icon bg-success">
              <i class="fas fa-history"></i>
            </div>
            <div class="stat-content">
              <h3 class="stat-number">{{ userStats.totalReservations }}</h3>
              <p class="stat-label">Total Bookings</p>
            </div>
          </div>
        </div>

        <div class="col-xl-4 col-md-6">
          <div class="stat-card">
            <div class="stat-icon bg-info">
              <i class="fas fa-rupee-sign"></i>
            </div>
            <div class="stat-content">
              <h3 class="stat-number">₹{{ userStats.totalSpent }}</h3>
              <p class="stat-label">Total Spent</p>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Quick Actions -->
    <div class="container-fluid mt-4">
      <div class="row g-4">
        <div class="col-md-4">
          <div class="action-card">
            <div class="action-icon">
              <i class="fas fa-plus-circle"></i>
            </div>
            <h5 class="card-title">New Booking</h5>
            <p class="card-text">Find and book a parking spot</p>
            <router-link to="/booking" class="btn btn-primary">
              <i class="fas fa-car me-2"></i>
              Book Now
            </router-link>
          </div>
        </div>

        <div class="col-md-4">
          <div class="action-card">
            <div class="action-icon">
              <i class="fas fa-list-alt"></i>
            </div>
            <h5 class="card-title">My Reservations</h5>
            <p class="card-text">View and manage your bookings</p>
            <button @click="viewReservations" class="btn btn-success">
              <i class="fas fa-eye me-2"></i>
              View All
            </button>
          </div>
        </div>

        <div class="col-md-4">
          <div class="action-card">
            <div class="action-icon">
              <i class="fas fa-user-edit"></i>
            </div>
            <h5 class="card-title">Profile Settings</h5>
            <p class="card-text">Update your account information</p>
            <button @click="editProfile" class="btn btn-info">
              <i class="fas fa-cog me-2"></i>
              Edit Profile
            </button>
          </div>
        </div>
      </div>
    </div>

    <!-- Active Reservations -->
    <div class="container-fluid mt-4">
      <div class="row">
        <div class="col-12">
          <div class="reservations-card">
            <h5 class="card-title">
              <i class="fas fa-clock me-2"></i>
              Active Reservations
            </h5>
            
            <div v-if="!activeReservations || activeReservations.length === 0" class="text-center py-5">
              <i class="fas fa-calendar-times fa-3x text-muted mb-3"></i>
              <p class="text-muted">No active reservations</p>
              <router-link to="/booking" class="btn btn-primary">
                <i class="fas fa-plus me-2"></i>
                Make a Booking
              </router-link>
            </div>

            <div v-else class="reservation-list">
              <div
                v-for="reservation in (activeReservations || [])"
                :key="reservation.id"
                class="reservation-item"
              >
                <div class="reservation-info">
                  <div class="reservation-header">
                    <h6 class="reservation-title">
                      {{ reservation.lot_name }} - Spot {{ reservation.spot_number }}
                    </h6>
                    <span class="badge bg-success">Active</span>
                  </div>
                  <div class="reservation-details">
                    <p class="mb-1">
                      <i class="fas fa-calendar me-2"></i>
                      {{ formatDate(reservation.start_time) }}
                    </p>
                    <p class="mb-1">
                      <i class="fas fa-clock me-2"></i>
                      {{ formatTime(reservation.start_time) }} - {{ formatTime(reservation.end_time) }}
                    </p>
                    <p class="mb-0">
                      <i class="fas fa-rupee-sign me-2"></i>
                      ₹{{ reservation.total_cost }}
                    </p>
                  </div>
                </div>
                <div class="reservation-actions">
                  <button
                    @click="extendReservation(reservation.id)"
                    class="btn btn-sm btn-outline-primary me-2"
                  >
                    <i class="fas fa-plus"></i>
                    Extend
                  </button>
                  <button
                    @click="cancelReservation(reservation.id)"
                    class="btn btn-sm btn-outline-danger"
                  >
                    <i class="fas fa-times"></i>
                    Cancel
                  </button>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Profile Edit Modal -->
    <div
      class="modal fade"
      id="profileModal"
      tabindex="-1"
      ref="profileModal"
    >
      <div class="modal-dialog">
        <div class="modal-content">
          <div class="modal-header">
            <h5 class="modal-title">
              <i class="fas fa-user-edit me-2"></i>
              Edit Profile
            </h5>
            <button
              type="button"
              class="btn-close"
              data-bs-dismiss="modal"
            ></button>
          </div>
          <div class="modal-body">
            <form @submit.prevent="updateUserProfile">
              <div class="mb-3">
                <label class="form-label">Full Name</label>
                <input
                  v-model="profileForm.full_name"
                  type="text"
                  class="form-control"
                  required
                />
              </div>
              <div class="mb-3">
                <label class="form-label">Email</label>
                <input
                  v-model="profileForm.email"
                  type="email"
                  class="form-control"
                  required
                />
              </div>
              <div class="mb-3">
                <label class="form-label">Phone</label>
                <input
                  v-model="profileForm.phone"
                  type="tel"
                  class="form-control"
                  required
                />
              </div>
              <div class="modal-footer">
                <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">
                  Cancel
                </button>
                <button type="submit" class="btn btn-primary">
                  <i class="fas fa-save me-2"></i>
                  Save Changes
                </button>
              </div>
            </form>
          </div>
        </div>
      </div>
    </div>
  </div>
  
  <!-- Loading/Redirecting state -->
  <div v-else class="loading-container">
    <div class="text-center">
      <div class="spinner-border text-primary mb-3" role="status">
        <span class="visually-hidden">Loading...</span>
      </div>
      <p>Redirecting...</p>
    </div>
  </div>
</template>

<script>
import { mapState, mapActions, mapGetters } from 'vuex'

export default {
  name: 'UserDashboard',
  data() {
    return {
      profileForm: {
        full_name: '',
        email: '',
        phone: ''
      }
    }
  },
  computed: {
    ...mapState('auth', ['user']),
    ...mapGetters('user', ['userStats', 'activeReservations'])
  },
  async mounted() {
    await this.loadUserData()
    this.initProfileForm()
  },
  methods: {
    ...mapActions('auth', ['updateProfile']),
    ...mapActions('user', ['fetchUserStats', 'fetchUserReservations', 'cancelUserReservation', 'extendUserReservation', 'initializeUserData']),
    
    async logout() {
      try {
        await this.$store.dispatch('auth/logout')
        this.$router.push('/login')
      } catch (error) {
        console.error('Logout error:', error)
        // Force redirect even if logout fails
        this.$router.push('/login')
      }
    },
    
    async loadUserData() {
      try {
        // Initialize user data first to ensure all arrays are set
        this.initializeUserData()
        
        // Then try to fetch actual data
        await this.fetchUserStats()
        await this.fetchUserReservations()
      } catch (error) {
        console.error('Error loading user data:', error)
        // Even if API calls fail, the store should have safe defaults
      }
    },

    initProfileForm() {
      this.profileForm = {
        full_name: this.user?.full_name || '',
        email: this.user?.email || '',
        phone: this.user?.phone || ''
      }
    },

    viewReservations() {
      this.$router.push('/user/reservations')
    },

    editProfile() {
      const modal = new bootstrap.Modal(this.$refs.profileModal)
      modal.show()
    },

    async updateUserProfile() {
      try {
        await this.updateProfile(this.profileForm)
        const modal = bootstrap.Modal.getInstance(this.$refs.profileModal)
        modal.hide()
        
        // Show success message
        alert('Profile updated successfully!')
      } catch (error) {
        console.error('Error updating profile:', error)
        alert('Failed to update profile')
      }
    },

    async cancelReservation(reservationId) {
      if (confirm('Are you sure you want to cancel this reservation?')) {
        try {
          await this.cancelUserReservation(reservationId)
          await this.loadUserData() // Refresh data
          alert('Reservation cancelled successfully!')
        } catch (error) {
          console.error('Error cancelling reservation:', error)
          alert('Failed to cancel reservation')
        }
      }
    },

    async extendReservation(reservationId) {
      // This would open a modal or navigate to extend reservation page
      this.$router.push(`/booking/extend/${reservationId}`)
    },

    formatDate(timestamp) {
      return new Date(timestamp).toLocaleDateString()
    },

    formatTime(timestamp) {
      return new Date(timestamp).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
    }
  }
}
</script>

<style scoped>
.user-dashboard {
  min-height: 100vh;
  background: #f8f9fa;
}

.dashboard-header {
  background: white;
  padding: 20px 0;
  box-shadow: 0 2px 4px rgba(0,0,0,0.1);
}

.dashboard-header h1 {
  color: #2c3e50;
  font-weight: 600;
}

.stat-card {
  background: white;
  border-radius: 12px;
  padding: 25px;
  box-shadow: 0 4px 12px rgba(0,0,0,0.05);
  display: flex;
  align-items: center;
  transition: transform 0.3s ease;
}

.stat-card:hover {
  transform: translateY(-5px);
}

.stat-icon {
  width: 60px;
  height: 60px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  margin-right: 20px;
}

.stat-icon i {
  font-size: 24px;
  color: white;
}

.stat-number {
  font-size: 2rem;
  font-weight: 700;
  margin-bottom: 5px;
  color: #2c3e50;
}

.stat-label {
  color: #6c757d;
  margin-bottom: 0;
  font-size: 0.9rem;
}

.action-card {
  background: white;
  border-radius: 12px;
  padding: 25px;
  box-shadow: 0 4px 12px rgba(0,0,0,0.05);
  text-align: center;
  height: 100%;
  transition: transform 0.3s ease;
}

.action-card:hover {
  transform: translateY(-5px);
}

.action-icon {
  width: 80px;
  height: 80px;
  border-radius: 50%;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  display: flex;
  align-items: center;
  justify-content: center;
  margin: 0 auto 20px;
}

.action-icon i {
  font-size: 32px;
  color: white;
}

.reservations-card, .nearby-lots-card {
  background: white;
  border-radius: 12px;
  padding: 25px;
  box-shadow: 0 4px 12px rgba(0,0,0,0.05);
  height: 100%;
}

.card-title {
  color: #2c3e50;
  font-weight: 600;
  margin-bottom: 20px;
}

.reservation-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 20px;
  border: 1px solid #e9ecef;
  border-radius: 8px;
  margin-bottom: 15px;
  transition: all 0.3s ease;
}

.reservation-item:hover {
  border-color: #667eea;
  box-shadow: 0 4px 12px rgba(102, 126, 234, 0.1);
}

.reservation-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 10px;
}

.reservation-title {
  color: #2c3e50;
  font-weight: 600;
  margin-bottom: 0;
}

.reservation-details p {
  color: #6c757d;
  font-size: 0.9rem;
}

.lot-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 15px 0;
  border-bottom: 1px solid #e9ecef;
}

.lot-item:last-child {
  border-bottom: none;
}

.lot-name {
  color: #2c3e50;
  font-weight: 600;
  margin-bottom: 5px;
}

.lot-distance {
  color: #6c757d;
  font-size: 0.9rem;
  margin-bottom: 5px;
}

.lot-availability {
  font-size: 0.9rem;
}

.available-spots {
  color: #28a745;
  font-weight: 600;
}

.total-spots {
  color: #6c757d;
}

.lot-price {
  color: #2c3e50;
  font-weight: 600;
}

.bg-primary { background-color: #007bff !important; }
.bg-success { background-color: #28a745 !important; }
.bg-info { background-color: #17a2b8 !important; }
.bg-warning { background-color: #ffc107 !important; }

.loading-container {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: #f8f9fa;
}

@media (max-width: 768px) {
  .dashboard-header {
    text-align: center;
  }
  
  .dashboard-header .col-md-6:last-child {
    text-align: center !important;
    margin-top: 15px;
  }

  .reservation-item {
    flex-direction: column;
    align-items: stretch;
  }

  .reservation-actions {
    margin-top: 15px;
    text-align: center;
  }
}
</style>
