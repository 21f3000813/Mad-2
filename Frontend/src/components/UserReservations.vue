<template>
  <div class="user-reservations">
    <div class="container-fluid py-4">
      <div class="row">
        <div class="col-12">
          <div class="card">
            <div class="card-header bg-primary text-white">
              <h4 class="mb-0">
                <i class="fas fa-list-alt me-2"></i>
                My Reservations
              </h4>
            </div>
            <div class="card-body">
              <!-- Filter Options -->
              <div class="row mb-4">
                <div class="col-md-4">
                  <select v-model="selectedStatus" @change="filterReservations" class="form-select">
                    <option value="">All Reservations</option>
                    <option value="reserved">Reserved</option>
                    <option value="active">Active</option>
                    <option value="completed">Completed</option>
                    <option value="cancelled">Cancelled</option>
                  </select>
                </div>
                <div class="col-md-4">
                  <button @click="loadReservations" class="btn btn-outline-primary">
                    <i class="fas fa-sync-alt me-1"></i>
                    Refresh
                  </button>
                </div>
              </div>

              <!-- Loading State -->
              <div v-if="loading" class="text-center py-4">
                <div class="spinner-border text-primary" role="status">
                  <span class="visually-hidden">Loading...</span>
                </div>
              </div>

              <!-- Error State -->
              <div v-if="error" class="alert alert-danger">
                <i class="fas fa-exclamation-triangle me-2"></i>
                {{ error }}
              </div>

              <!-- No Reservations -->
              <div v-if="!loading && !error && filteredReservations.length === 0" class="text-center py-5">
                <i class="fas fa-car-side fa-3x text-muted mb-3"></i>
                <h5 class="text-muted">No reservations found</h5>
                <p class="text-muted">You haven't made any reservations yet.</p>
                <router-link to="/booking" class="btn btn-primary">
                  <i class="fas fa-plus me-1"></i>
                  Make a Reservation
                </router-link>
              </div>

              <!-- Reservations List -->
              <div v-if="!loading && !error && filteredReservations.length > 0">
                <div class="row">
                  <div v-for="reservation in filteredReservations" :key="reservation.id" class="col-md-6 col-lg-4 mb-4">
                    <div class="card h-100 shadow-sm">
                      <div class="card-header d-flex justify-content-between align-items-center">
                        <h6 class="mb-0">
                          <i class="fas fa-ticket-alt me-1"></i>
                          {{ reservation.reservation_id }}
                        </h6>
                        <span :class="getStatusBadgeClass(reservation.status)">
                          {{ getStatusText(reservation.status) }}
                        </span>
                      </div>
                      <div class="card-body">
                        <!-- Parking Lot Info -->
                        <div class="mb-3">
                          <h6 class="text-primary">
                            <i class="fas fa-map-marker-alt me-1"></i>
                            {{ reservation.lot ? reservation.lot.name : 'Unknown Location' }}
                          </h6>
                          <small class="text-muted">
                            {{ reservation.lot ? reservation.lot.prime_location_name : '' }}
                          </small>
                        </div>

                        <!-- Spot Info -->
                        <div class="mb-3">
                          <strong>Spot:</strong> {{ reservation.spot ? reservation.spot.spot_number : 'N/A' }}
                          <br>
                          <strong>Vehicle:</strong> {{ reservation.vehicle_number || 'Not specified' }}
                        </div>

                        <!-- Timing Info -->
                        <div class="mb-3">
                          <small class="text-muted">
                            <i class="fas fa-calendar me-1"></i>
                            Reserved: {{ formatDate(reservation.reserved_at) }}
                          </small>
                          <br>
                          <small v-if="reservation.parking_timestamp" class="text-muted">
                            <i class="fas fa-play me-1"></i>
                            Started: {{ formatDate(reservation.parking_timestamp) }}
                          </small>
                          <br>
                          <small v-if="reservation.leaving_timestamp" class="text-muted">
                            <i class="fas fa-stop me-1"></i>
                            Ended: {{ formatDate(reservation.leaving_timestamp) }}
                          </small>
                        </div>

                        <!-- Cost Info -->
                        <div class="mb-3">
                          <div class="d-flex justify-content-between">
                            <span>Rate:</span>
                            <span class="text-success">₹{{ reservation.hourly_rate }}/hr</span>
                          </div>
                          <div class="d-flex justify-content-between">
                            <strong>Total Cost:</strong>
                            <strong class="text-success">₹{{ reservation.parking_cost || 0 }}</strong>
                          </div>
                        </div>

                        <!-- Notes -->
                        <div v-if="reservation.notes" class="mb-3">
                          <small class="text-muted">
                            <i class="fas fa-sticky-note me-1"></i>
                            {{ reservation.notes }}
                          </small>
                        </div>
                      </div>

                      <!-- Action Buttons -->
                      <div class="card-footer bg-transparent">
                        <div class="btn-group w-100" role="group">
                          <button 
                            v-if="reservation.status === 'reserved'" 
                            @click="checkinReservation(reservation.id)"
                            class="btn btn-success btn-sm"
                            :disabled="actionLoading[reservation.id]"
                          >
                            <i class="fas fa-sign-in-alt me-1"></i>
                            Check In
                          </button>
                          
                          <button 
                            v-if="reservation.status === 'active'" 
                            @click="checkoutReservation(reservation.id)"
                            class="btn btn-warning btn-sm"
                            :disabled="actionLoading[reservation.id]"
                          >
                            <i class="fas fa-sign-out-alt me-1"></i>
                            Check Out
                          </button>
                          
                          <button 
                            v-if="['reserved', 'active'].includes(reservation.status)" 
                            @click="cancelReservation(reservation.id)"
                            class="btn btn-danger btn-sm"
                            :disabled="actionLoading[reservation.id]"
                          >
                            <i class="fas fa-times me-1"></i>
                            Cancel
                          </button>
                        </div>
                      </div>
                    </div>
                  </div>
                </div>

                <!-- Pagination -->
                <nav v-if="pagination && pagination.pages > 1" aria-label="Reservations pagination">
                  <ul class="pagination justify-content-center">
                    <li class="page-item" :class="{ disabled: !pagination.has_prev }">
                      <button class="page-link" @click="changePage(pagination.page - 1)" :disabled="!pagination.has_prev">
                        Previous
                      </button>
                    </li>
                    <li v-for="page in getPageNumbers()" :key="page" class="page-item" :class="{ active: page === pagination.page }">
                      <button class="page-link" @click="changePage(page)">{{ page }}</button>
                    </li>
                    <li class="page-item" :class="{ disabled: !pagination.has_next }">
                      <button class="page-link" @click="changePage(pagination.page + 1)" :disabled="!pagination.has_next">
                        Next
                      </button>
                    </li>
                  </ul>
                </nav>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import axios from 'axios'
import { reactive } from 'vue'

export default {
  name: 'UserReservations',
  data() {
    return {
      reservations: [],
      filteredReservations: [],
      selectedStatus: '',
      loading: false,
      error: null,
      actionLoading: reactive({}),
      pagination: null,
      currentPage: 1
    }
  },
  async mounted() {
    await this.loadReservations()
  },
  methods: {
    async loadReservations(page = 1) {
      this.loading = true
      this.error = null
      
      try {
        const response = await axios.get(`/user/reservations?page=${page}&per_page=12`)
        
        if (response.data.success) {
          this.reservations = response.data.data.reservations
          this.pagination = response.data.data.pagination
          this.currentPage = page
          this.filterReservations()
        } else {
          this.error = response.data.message || 'Failed to load reservations'
        }
      } catch (error) {
        console.error('Error loading reservations:', error)
        this.error = error.response?.data?.message || 'Failed to load reservations'
      } finally {
        this.loading = false
      }
    },

    filterReservations() {
      if (this.selectedStatus) {
        this.filteredReservations = this.reservations.filter(
          reservation => reservation.status === this.selectedStatus
        )
      } else {
        this.filteredReservations = [...this.reservations]
      }
    },

    async checkinReservation(reservationId) {
      this.actionLoading[reservationId] = true
      
      try {
        const response = await axios.post(`/user/reservations/${reservationId}/checkin`, {}, {
          headers: {
            'Content-Type': 'application/json'
          }
        })
        
        if (response.data.success) {
          this.showToast('Check-in successful!', 'success')
          await this.loadReservations(this.currentPage)
        } else {
          this.showToast(response.data.message || 'Check-in failed', 'error')
        }
      } catch (error) {
        console.error('Check-in error:', error)
        this.showToast(error.response?.data?.message || 'Check-in failed', 'error')
      } finally {
        delete this.actionLoading[reservationId]
      }
    },

    async checkoutReservation(reservationId) {
      this.actionLoading[reservationId] = true
      
      try {
        const response = await axios.post(`/user/reservations/${reservationId}/checkout`, {}, {
          headers: {
            'Content-Type': 'application/json'
          }
        })
        
        if (response.data.success) {
          this.showToast('Check-out successful!', 'success')
          await this.loadReservations(this.currentPage)
        } else {
          this.showToast(response.data.message || 'Check-out failed', 'error')
        }
      } catch (error) {
        console.error('Check-out error:', error)
        this.showToast(error.response?.data?.message || 'Check-out failed', 'error')
      } finally {
        delete this.actionLoading[reservationId]
      }
    },

    async cancelReservation(reservationId) {
      if (!confirm('Are you sure you want to cancel this reservation?')) {
        return
      }

      this.actionLoading[reservationId] = true
      
      try {
        const response = await axios.post(`/user/reservations/${reservationId}/cancel`, {}, {
          headers: {
            'Content-Type': 'application/json'
          }
        })
        
        if (response.data.success) {
          this.showToast('Reservation cancelled successfully!', 'success')
          await this.loadReservations(this.currentPage)
        } else {
          this.showToast(response.data.message || 'Cancellation failed', 'error')
        }
      } catch (error) {
        console.error('Cancel error:', error)
        this.showToast(error.response?.data?.message || 'Cancellation failed', 'error')
      } finally {
        delete this.actionLoading[reservationId]
      }
    },

    changePage(page) {
      if (page >= 1 && page <= this.pagination.pages) {
        this.loadReservations(page)
      }
    },

    getPageNumbers() {
      const pages = []
      const current = this.pagination.page
      const total = this.pagination.pages
      
      // Show max 5 pages around current page
      const start = Math.max(1, current - 2)
      const end = Math.min(total, current + 2)
      
      for (let i = start; i <= end; i++) {
        pages.push(i)
      }
      
      return pages
    },

    getStatusBadgeClass(status) {
      const classes = {
        'reserved': 'badge bg-info',
        'active': 'badge bg-success',
        'completed': 'badge bg-secondary',
        'cancelled': 'badge bg-danger',
        'expired': 'badge bg-warning'
      }
      return classes[status] || 'badge bg-light'
    },

    getStatusText(status) {
      const texts = {
        'reserved': 'Reserved',
        'active': 'Active',
        'completed': 'Completed',
        'cancelled': 'Cancelled',
        'expired': 'Expired'
      }
      return texts[status] || status
    },

    formatDate(dateString) {
      if (!dateString) return 'N/A'
      
      try {
        const date = new Date(dateString)
        return date.toLocaleString('en-IN', {
          year: 'numeric',
          month: 'short',
          day: 'numeric',
          hour: '2-digit',
          minute: '2-digit',
          timeZone: 'Asia/Kolkata'
        })
      } catch (error) {
        return 'Invalid Date'
      }
    },

    showToast(message, type = 'info') {
      // Simple alert for now - you can replace with a proper toast library
      if (type === 'success') {
        alert('✅ ' + message)
      } else if (type === 'error') {
        alert('❌ ' + message)
      } else {
        alert(message)
      }
    }
  }
}
</script>

<style scoped>
.user-reservations {
  min-height: 100vh;
  background-color: #f8f9fa;
}

.card {
  transition: transform 0.2s ease-in-out, box-shadow 0.2s ease-in-out;
}

.card:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 8px rgba(0,0,0,0.1);
}

.badge {
  font-size: 0.75em;
}

.btn-group .btn {
  flex: 1;
}

.pagination {
  margin-top: 2rem;
}

.text-success {
  color: #28a745 !important;
}

.text-primary {
  color: #007bff !important;
}

@media (max-width: 768px) {
  .col-md-6 {
    margin-bottom: 1.5rem;
  }
  
  .btn-group .btn {
    font-size: 0.875rem;
    padding: 0.375rem 0.5rem;
  }
}
</style>
