<template>
  <div class="admin-dashboard" v-if="user">
    <!-- Header -->
    <header class="dashboard-header">
      <div class="container-fluid">
        <div class="row align-items-center">
          <div class="col-md-6">
            <h1 class="mb-0">
              <i class="fas fa-tachometer-alt me-2"></i>
              Admin Dashboard
            </h1>
            <p class="text-muted mb-0">Welcome back, {{ user?.full_name || 'Admin' }}</p>
          </div>
          <div class="col-md-6 text-end">
            <button @click="logout" class="btn btn-outline-danger">
              <i class="fas fa-sign-out-alt me-2"></i>
              Logout
            </button>
          </div>
        </div>
      </div>
    </header>

    <!-- Stats Cards -->
    <div class="container-fluid mt-4">
      <div class="row g-4">
        <div class="col-xl-3 col-md-6">
          <div class="stat-card">
            <div class="stat-icon bg-primary">
              <i class="fas fa-car"></i>
            </div>
            <div class="stat-content">
              <h3 class="stat-number">{{ stats.totalSpots }}</h3>
              <p class="stat-label">Total Parking Spots</p>
            </div>
          </div>
        </div>

        <div class="col-xl-3 col-md-6">
          <div class="stat-card">
            <div class="stat-icon bg-success">
              <i class="fas fa-check-circle"></i>
            </div>
            <div class="stat-content">
              <h3 class="stat-number">{{ stats.availableSpots }}</h3>
              <p class="stat-label">Available Spots</p>
            </div>
          </div>
        </div>

        <div class="col-xl-3 col-md-6">
          <div class="stat-card">
            <div class="stat-icon bg-warning">
              <i class="fas fa-clock"></i>
            </div>
            <div class="stat-content">
              <h3 class="stat-number">{{ stats.activeReservations }}</h3>
              <p class="stat-label">Active Reservations</p>
            </div>
          </div>
        </div>

        <div class="col-xl-3 col-md-6">
          <div class="stat-card">
            <div class="stat-icon bg-info">
              <i class="fas fa-dollar-sign"></i>
            </div>
            <div class="stat-content">
              <h3 class="stat-number">${{ stats.todayRevenue }}</h3>
              <p class="stat-label">Today's Revenue</p>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Quick Actions -->
    <div class="container-fluid mt-4">
      <div class="row g-4">
        <div class="col-md-6">
          <div class="action-card">
            <h5 class="card-title">
              <i class="fas fa-building me-2"></i>
              Parking Lot Management
            </h5>
            <p class="card-text">Manage parking lots, spots, and availability</p>
            <router-link to="/admin/lots" class="btn btn-primary">
              <i class="fas fa-cog me-2"></i>
              Manage Lots
            </router-link>
          </div>
        </div>

        <div class="col-md-6">
          <div class="action-card">
            <h5 class="card-title">
              <i class="fas fa-calendar-alt me-2"></i>
              Reservations
            </h5>
            <p class="card-text">View and manage all parking reservations</p>
            <button @click="viewReservations" class="btn btn-success">
              <i class="fas fa-eye me-2"></i>
              View Reservations
            </button>
          </div>
        </div>
      </div>
    </div>

    <!-- Recent Activities -->
    <div class="container-fluid mt-4">
      <div class="row">
        <div class="col-md-8">
          <div class="activity-card">
            <h5 class="card-title">
              <i class="fas fa-clock me-2"></i>
              Recent Activities
            </h5>
            <div class="activity-list">
              <div
                v-for="activity in recentActivities"
                :key="activity.id"
                class="activity-item"
              >
                <div class="activity-icon">
                  <i :class="activity.icon"></i>
                </div>
                <div class="activity-content">
                  <p class="activity-text">{{ activity.description }}</p>
                  <small class="activity-time">{{ formatTime(activity.timestamp) }}</small>
                </div>
              </div>
            </div>
          </div>
        </div>

        <div class="col-md-4">
          <div class="chart-card">
            <h5 class="card-title">
              <i class="fas fa-chart-pie me-2"></i>
              Occupancy Rate
            </h5>
            <div class="chart-container">
              <canvas ref="occupancyChart"></canvas>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Reservations Modal -->
    <div
      class="modal fade"
      id="reservationsModal"
      tabindex="-1"
      ref="reservationsModal"
    >
      <div class="modal-dialog modal-xl">
        <div class="modal-content">
          <div class="modal-header">
            <h5 class="modal-title">
              <i class="fas fa-calendar-alt me-2"></i>
              All Reservations
            </h5>
            <button
              type="button"
              class="btn-close"
              data-bs-dismiss="modal"
            ></button>
          </div>
          <div class="modal-body">
            <div class="table-responsive">
              <table class="table table-striped">
                <thead>
                  <tr>
                    <th>Reservation ID</th>
                    <th>User</th>
                    <th>Parking Lot</th>
                    <th>Spot</th>
                    <th>Start Time</th>
                    <th>End Time</th>
                    <th>Status</th>
                    <th>Actions</th>
                  </tr>
                </thead>
                <tbody>
                  <tr
                    v-for="reservation in reservations"
                    :key="reservation.id"
                  >
                    <td>{{ reservation.id }}</td>
                    <td>{{ reservation.user_name }}</td>
                    <td>{{ reservation.lot_name }}</td>
                    <td>{{ reservation.spot_number }}</td>
                    <td>{{ formatDateTime(reservation.start_time) }}</td>
                    <td>{{ formatDateTime(reservation.end_time) }}</td>
                    <td>
                      <span :class="getStatusClass(reservation.status)">
                        {{ reservation.status }}
                      </span>
                    </td>
                    <td>
                      <button
                        @click="cancelReservation(reservation.id)"
                        class="btn btn-sm btn-danger me-2"
                        v-if="reservation.status === 'active'"
                      >
                        <i class="fas fa-times"></i>
                      </button>
                    </td>
                  </tr>
                </tbody>
              </table>
            </div>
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
import { Chart, registerables } from 'chart.js'

Chart.register(...registerables)

export default {
  name: 'AdminDashboard',
  data() {
    return {
      occupancyChart: null,
      reservations: [],
      recentActivities: [
        {
          id: 1,
          description: 'New user registered: john_doe',
          timestamp: new Date(),
          icon: 'fas fa-user-plus text-success'
        },
        {
          id: 2,
          description: 'Parking spot A-12 reserved',
          timestamp: new Date(Date.now() - 10 * 60000),
          icon: 'fas fa-car text-info'
        },
        {
          id: 3,
          description: 'Payment received for reservation #123',
          timestamp: new Date(Date.now() - 25 * 60000),
          icon: 'fas fa-dollar-sign text-success'
        }
      ]
    }
  },
  computed: {
    ...mapState('auth', ['user']),
    ...mapGetters('admin', ['stats'])
  },
  async mounted() {
    await this.loadDashboardData()
    this.initOccupancyChart()
  },
  methods: {
    ...mapActions('admin', ['fetchStats', 'fetchAllReservations', 'cancelReservation']),
    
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
    
    async loadDashboardData() {
      try {
        await this.fetchStats()
      } catch (error) {
        console.error('Error loading dashboard data:', error)
      }
    },

    async viewReservations() {
      try {
        this.reservations = await this.fetchAllReservations()
        const modal = new bootstrap.Modal(this.$refs.reservationsModal)
        modal.show()
      } catch (error) {
        console.error('Error loading reservations:', error)
      }
    },

    initOccupancyChart() {
      this.$nextTick(() => {
        if (!this.$refs.occupancyChart) {
          console.warn('Chart canvas not found')
          return
        }
        
        const ctx = this.$refs.occupancyChart.getContext('2d')
        const occupiedSpots = this.stats.totalSpots - this.stats.availableSpots
        
        // Destroy existing chart if it exists
        if (this.occupancyChart) {
          this.occupancyChart.destroy()
        }
        
        this.occupancyChart = new Chart(ctx, {
          type: 'doughnut',
          data: {
            labels: ['Occupied', 'Available'],
            datasets: [{
              data: [occupiedSpots, this.stats.availableSpots],
              backgroundColor: ['#dc3545', '#28a745'],
              borderWidth: 0
            }]
          },
          options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
              legend: {
                position: 'bottom'
              }
            }
          }
        })
      })
    },

    formatTime(timestamp) {
      return new Date(timestamp).toLocaleTimeString()
    },

    formatDateTime(timestamp) {
      return new Date(timestamp).toLocaleString()
    },

    getStatusClass(status) {
      const classes = {
        'active': 'badge bg-success',
        'completed': 'badge bg-primary',
        'cancelled': 'badge bg-danger'
      }
      return classes[status] || 'badge bg-secondary'
    },

    async cancelReservation(reservationId) {
      if (confirm('Are you sure you want to cancel this reservation?')) {
        try {
          await this.cancelReservation(reservationId)
          // Refresh reservations list
          this.reservations = await this.fetchAllReservations()
          await this.loadDashboardData() // Refresh stats
        } catch (error) {
          console.error('Error cancelling reservation:', error)
        }
      }
    }
  }
}
</script>

<style scoped>
.admin-dashboard {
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

.action-card, .activity-card, .chart-card {
  background: white;
  border-radius: 12px;
  padding: 25px;
  box-shadow: 0 4px 12px rgba(0,0,0,0.05);
  height: 100%;
}

.card-title {
  color: #2c3e50;
  font-weight: 600;
  margin-bottom: 15px;
}

.activity-list {
  max-height: 300px;
  overflow-y: auto;
}

.activity-item {
  display: flex;
  align-items: center;
  padding: 15px 0;
  border-bottom: 1px solid #e9ecef;
}

.activity-item:last-child {
  border-bottom: none;
}

.activity-icon {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  background: #f8f9fa;
  display: flex;
  align-items: center;
  justify-content: center;
  margin-right: 15px;
}

.activity-text {
  margin-bottom: 5px;
  color: #2c3e50;
}

.activity-time {
  color: #6c757d;
}

.chart-container {
  height: 250px;
  position: relative;
}

.bg-primary { background-color: #007bff !important; }
.bg-success { background-color: #28a745 !important; }
.bg-warning { background-color: #ffc107 !important; }
.bg-info { background-color: #17a2b8 !important; }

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
}
</style>
