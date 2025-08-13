<template>
  <div class="booking-container">
    <!-- Header -->
    <div class="booking-header">
      <div class="container-fluid">
        <div class="row align-items-center">
          <div class="col-md-6">
            <h2 class="mb-0">
              <i class="fas fa-calendar-plus me-2"></i>
              Book Parking Spot
            </h2>
            <p class="text-muted mb-0">Find and reserve your parking spot</p>
          </div>
          <div class="col-md-6 text-end">
            <router-link to="/user/reservations" class="btn btn-outline-primary me-2">
              <i class="fas fa-list-alt me-2"></i>
              My Reservations
            </router-link>
            <router-link to="/dashboard" class="btn btn-outline-secondary">
              <i class="fas fa-arrow-left me-2"></i>
              Back to Dashboard
            </router-link>
          </div>
        </div>
      </div>
    </div>

    <!-- Search Form -->
    <div class="container-fluid mt-4">
      <div class="search-card">
        <h5 class="card-title">
          <i class="fas fa-search me-2"></i>
          Search Available Spots
        </h5>
        
        <form @submit.prevent="searchSpots" class="search-form">
          <div class="row g-3">
            <div class="col-md-3">
              <label class="form-label">Date</label>
              <input
                v-model="searchForm.date"
                type="date"
                class="form-control"
                :min="today"
                required
              />
            </div>

            <div class="col-md-2">
              <label class="form-label">Start Time</label>
              <input
                v-model="searchForm.startTime"
                type="time"
                class="form-control"
                required
              />
            </div>

            <div class="col-md-2">
              <label class="form-label">End Time</label>
              <input
                v-model="searchForm.endTime"
                type="time"
                class="form-control"
                required
              />
            </div>

            <div class="col-md-3">
              <label class="form-label">Location (Optional)</label>
              <input
                v-model="searchForm.location"
                type="text"
                class="form-control"
                placeholder="Search by location"
              />
            </div>

            <div class="col-md-2">
              <label class="form-label">&nbsp;</label>
              <button
                type="submit"
                class="btn btn-primary w-100"
                :disabled="searching"
              >
                <span v-if="searching" class="spinner-border spinner-border-sm me-2"></span>
                <i v-else class="fas fa-search me-2"></i>
                {{ searching ? 'Searching...' : 'Search' }}
              </button>
            </div>
          </div>
        </form>
      </div>
    </div>

    <!-- Search Results -->
    <div class="container-fluid mt-4" v-if="searchResults.length > 0">
      <div class="results-header">
        <h5>
          <i class="fas fa-list me-2"></i>
          Available Parking Spots ({{ searchResults.length }} found)
        </h5>
        <div class="sort-options">
          <select v-model="sortBy" @change="sortResults" class="form-select">
            <option value="price">Sort by Price</option>
            <option value="distance">Sort by Distance</option>
            <option value="rating">Sort by Rating</option>
          </select>
        </div>
      </div>

      <div class="row g-4">
        <div
          v-for="spot in sortedResults"
          :key="`${spot.lot_id}-${spot.id}`"
          class="col-xl-4 col-lg-6 col-md-12"
        >
          <div class="spot-card">
            <div class="spot-header">
              <div class="spot-info">
                <h6 class="lot-name">{{ spot.name }}</h6>
                <p class="spot-number">{{ spot.available_spots }} spots available</p>
              </div>
              <div class="spot-price">
                <span class="price">₹{{ calculateTotalCost(spot.price_per_hour) }}</span>
                <span class="price-label">Total</span>
              </div>
            </div>

            <div class="spot-details">
              <div class="detail-item">
                <i class="fas fa-map-marker-alt me-2"></i>
                <span>{{ spot.address }}</span>
              </div>
              <div class="detail-item">
                <i class="fas fa-clock me-2"></i>
                <span>₹{{ spot.price_per_hour }}/hour</span>
              </div>
              <div class="detail-item">
                <i class="fas fa-walking me-2"></i>
                <span>{{ spot.distance || '0.5 km' }} away</span>
              </div>
              <div class="detail-item">
                <i class="fas fa-star me-2"></i>
                <span>{{ spot.rating || '4.5' }} ⭐ ({{ spot.reviews || '25' }} reviews)</span>
              </div>
            </div>

            <div class="spot-features">
              <div class="features">
                <span class="badge bg-success" v-if="spot.covered">
                  <i class="fas fa-umbrella me-1"></i>Covered
                </span>
                <span class="badge bg-info" v-if="spot.ev_charging">
                  <i class="fas fa-bolt me-1"></i>EV Charging
                </span>
                <span class="badge bg-warning" v-if="spot.security">
                  <i class="fas fa-shield-alt me-1"></i>24/7 Security
                </span>
              </div>
            </div>

            <div class="spot-footer">
              <button
                @click="selectSpot(spot)"
                class="btn btn-primary w-100"
              >
                <i class="fas fa-car me-2"></i>
                Select This Spot
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- No Results -->
    <div class="container-fluid mt-4" v-if="searchPerformed && searchResults.length === 0">
      <div class="no-results">
        <div class="text-center py-5">
          <i class="fas fa-search fa-3x text-muted mb-3"></i>
          <h5 class="text-muted">No parking spots found</h5>
          <p class="text-muted">Try adjusting your search criteria or selecting a different time</p>
          <button @click="clearSearch" class="btn btn-outline-primary">
            <i class="fas fa-redo me-2"></i>
            Search Again
          </button>
        </div>
      </div>
    </div>

    <!-- Booking Confirmation Modal -->
    <div
      class="modal fade"
      id="bookingModal"
      tabindex="-1"
      ref="bookingModal"
    >
      <div class="modal-dialog modal-lg">
        <div class="modal-content">
          <div class="modal-header">
            <h5 class="modal-title">
              <i class="fas fa-calendar-check me-2"></i>
              Confirm Your Booking
            </h5>
            <button
              type="button"
              class="btn-close"
              data-bs-dismiss="modal"
            ></button>
          </div>
          <div class="modal-body" v-if="selectedSpot">
            <div class="booking-summary">
              <div class="row">
                <div class="col-md-6">
                  <h6>Parking Details</h6>
                  <div class="detail-group">
                    <p><strong>Location:</strong> {{ selectedSpot.lot_name }}</p>
                    <p><strong>Address:</strong> {{ selectedSpot.lot_address }}</p>
                    <p><strong>Spot Number:</strong> #{{ selectedSpot.spot_number }}</p>
                  </div>
                </div>
                <div class="col-md-6">
                  <h6>Booking Details</h6>
                  <div class="detail-group">
                    <p><strong>Date:</strong> {{ formatDate(searchForm.date) }}</p>
                    <p><strong>Time:</strong> {{ searchForm.startTime }} - {{ searchForm.endTime }}</p>
                    <p><strong>Duration:</strong> {{ calculateDuration() }} hours</p>
                  </div>
                </div>
              </div>

              <div class="cost-breakdown">
                <h6>Cost Breakdown</h6>
                <div class="cost-item">
                  <span>Hourly Rate:</span>
                  <span>₹{{ selectedSpot.price_per_hour }}</span>
                </div>
                <div class="cost-item">
                  <span>Duration:</span>
                  <span>{{ calculateDuration() }} hours</span>
                </div>
                <div class="cost-item">
                  <span>Subtotal:</span>
                  <span>₹{{ calculateSubtotal() }}</span>
                </div>
                <div class="cost-item">
                  <span>Service Fee:</span>
                  <span>₹{{ calculateServiceFee() }}</span>
                </div>
                <div class="cost-item total">
                  <span><strong>Total Cost:</strong></span>
                  <span><strong>₹{{ calculateTotalCost(selectedSpot.price_per_hour) }}</strong></span>
                </div>
              </div>

              <div class="payment-method">
                <h6>Payment Method</h6>
                <select v-model="bookingForm.paymentMethod" class="form-select">
                  <option value="card">Credit/Debit Card</option>
                  <option value="paypal">PayPal</option>
                  <option value="wallet">Digital Wallet</option>
                </select>
              </div>

              <div class="booking-notes">
                <h6>Special Instructions (Optional)</h6>
                <textarea
                  v-model="bookingForm.notes"
                  class="form-control"
                  rows="3"
                  placeholder="Any special instructions or notes..."
                ></textarea>
              </div>
            </div>
          </div>
          <div class="modal-footer">
            <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">
              Cancel
            </button>
            <button
              @click="confirmBooking"
              class="btn btn-success"
              :disabled="booking"
            >
              <span v-if="booking" class="spinner-border spinner-border-sm me-2"></span>
              <i v-else class="fas fa-check me-2"></i>
              {{ booking ? 'Processing...' : 'Confirm Booking' }}
            </button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { mapState, mapActions } from 'vuex'

export default {
  name: 'Booking',
  data() {
    return {
      searchForm: {
        date: '',
        startTime: '',
        endTime: '',
        location: ''
      },
      bookingForm: {
        paymentMethod: 'card',
        notes: ''
      },
      searchResults: [],
      selectedSpot: null,
      searching: false,
      booking: false,
      searchPerformed: false,
      sortBy: 'price'
    }
  },
  computed: {
    ...mapState('auth', ['user']),
    today() {
      return new Date().toISOString().split('T')[0]
    },
    sortedResults() {
      const results = [...this.searchResults]
      
      switch (this.sortBy) {
        case 'price':
          return results.sort((a, b) => a.hourly_rate - b.hourly_rate)
        case 'distance':
          return results.sort((a, b) => (a.distance || 0.5) - (b.distance || 0.5))
        case 'rating':
          return results.sort((a, b) => (b.rating || 4.5) - (a.rating || 4.5))
        default:
          return results
      }
    }
  },
  mounted() {
    this.initializeForm()
  },
  methods: {
    ...mapActions('user', ['searchParkingSpots', 'createReservation']),

    initializeForm() {
      // Set default date to today
      this.searchForm.date = this.today
      
      // Set default start time to current time (rounded up)
      const now = new Date()
      const currentHour = now.getHours()
      const nextHour = currentHour + 1
      this.searchForm.startTime = `${nextHour.toString().padStart(2, '0')}:00`
      
      // Set default end time to 2 hours later
      const endHour = nextHour + 2
      this.searchForm.endTime = `${endHour.toString().padStart(2, '0')}:00`
    },

    async searchSpots() {
      if (!this.validateSearchForm()) {
        return
      }

      this.searching = true
      this.searchPerformed = true

      try {
        const searchData = {
          date: this.searchForm.date,
          startTime: this.searchForm.startTime,
          endTime: this.searchForm.endTime,
          location: this.searchForm.location
        }

        this.searchResults = await this.searchParkingSpots(searchData)
        
        if (this.searchResults.length === 0) {
          alert('No available spots found for the selected time')
        } else {
          alert(`Found ${this.searchResults.length} available spots`)
        }

      } catch (error) {
        console.error('Error searching spots:', error)
        alert('Failed to search parking spots')
        this.searchResults = []
      } finally {
        this.searching = false
      }
    },

    validateSearchForm() {
      if (!this.searchForm.date || !this.searchForm.startTime || !this.searchForm.endTime) {
        alert('Please fill in all required fields')
        return false
      }

      if (this.searchForm.startTime >= this.searchForm.endTime) {
        alert('End time must be after start time')
        return false
      }

      const selectedDate = new Date(this.searchForm.date)
      const today = new Date()
      today.setHours(0, 0, 0, 0)

      if (selectedDate < today) {
        alert('Cannot book for past dates')
        return false
      }

      return true
    },

    selectSpot(spot) {
      this.selectedSpot = spot
      const modal = new bootstrap.Modal(this.$refs.bookingModal)
      modal.show()
    },

    async confirmBooking() {
      this.booking = true

      try {
        const bookingData = {
          lot_id: this.selectedSpot.id,  // This is the lot ID from search results
          start_time: `${this.searchForm.date}T${this.searchForm.startTime}:00`,
          end_time: `${this.searchForm.date}T${this.searchForm.endTime}:00`,
          total_cost: this.calculateTotalCost(this.selectedSpot.price_per_hour),
          payment_method: this.bookingForm.paymentMethod,
          notes: this.bookingForm.notes
        }

        await this.createReservation(bookingData)

        const modal = bootstrap.Modal.getInstance(this.$refs.bookingModal)
        modal.hide()

        alert('Booking confirmed successfully!')
        
        // Redirect to user dashboard
        setTimeout(() => {
          this.$router.push('/dashboard')
        }, 2000)

      } catch (error) {
        console.error('Error creating booking:', error)
        alert('Failed to confirm booking. Please try again.')
      } finally {
        this.booking = false
      }
    },

    calculateDuration() {
      if (!this.searchForm.startTime || !this.searchForm.endTime) return 0
      
      const start = new Date(`2000-01-01T${this.searchForm.startTime}:00`)
      const end = new Date(`2000-01-01T${this.searchForm.endTime}:00`)
      
      return Math.max(0, (end - start) / (1000 * 60 * 60))
    },

    calculateSubtotal() {
      if (!this.selectedSpot) return 0
      return (this.calculateDuration() * this.selectedSpot.price_per_hour).toFixed(2)
    },

    calculateServiceFee() {
      const subtotal = parseFloat(this.calculateSubtotal())
      return (subtotal * 0.1).toFixed(2) // 10% service fee
    },

    calculateTotalCost(hourlyRate) {
      const duration = this.calculateDuration()
      const subtotal = duration * hourlyRate
      const serviceFee = subtotal * 0.1
      return (subtotal + serviceFee).toFixed(2)
    },

    formatDate(dateString) {
      return new Date(dateString).toLocaleDateString('en-US', {
        weekday: 'long',
        year: 'numeric',
        month: 'long',
        day: 'numeric'
      })
    },

    sortResults() {
      // Sorting is handled by computed property
    },

    clearSearch() {
      this.searchResults = []
      this.searchPerformed = false
      this.initializeForm()
    }
  }
}
</script>

<style scoped>
.booking-container {
  min-height: 100vh;
  background: #f8f9fa;
}

.booking-header {
  background: white;
  padding: 20px 0;
  box-shadow: 0 2px 4px rgba(0,0,0,0.1);
}

.booking-header h2 {
  color: #2c3e50;
  font-weight: 600;
}

.search-card {
  background: white;
  border-radius: 12px;
  padding: 25px;
  box-shadow: 0 4px 12px rgba(0,0,0,0.05);
}

.card-title {
  color: #2c3e50;
  font-weight: 600;
  margin-bottom: 20px;
}

.results-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.results-header h5 {
  color: #2c3e50;
  font-weight: 600;
  margin-bottom: 0;
}

.sort-options select {
  width: 200px;
}

.spot-card {
  background: white;
  border-radius: 12px;
  box-shadow: 0 4px 12px rgba(0,0,0,0.05);
  overflow: hidden;
  transition: transform 0.3s ease;
}

.spot-card:hover {
  transform: translateY(-5px);
  box-shadow: 0 8px 25px rgba(0,0,0,0.1);
}

.spot-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  padding: 20px;
  border-bottom: 1px solid #e9ecef;
}

.lot-name {
  color: #2c3e50;
  font-weight: 600;
  margin-bottom: 5px;
}

.spot-number {
  color: #6c757d;
  margin-bottom: 0;
}

.spot-price {
  text-align: right;
}

.price {
  font-size: 1.5rem;
  font-weight: 700;
  color: #28a745;
  display: block;
}

.price-label {
  font-size: 0.8rem;
  color: #6c757d;
}

.spot-details {
  padding: 20px;
}

.detail-item {
  display: flex;
  align-items: center;
  margin-bottom: 10px;
  color: #6c757d;
}

.detail-item:last-child {
  margin-bottom: 0;
}

.detail-item i {
  color: #007bff;
  width: 20px;
}

.spot-features {
  padding: 0 20px 20px;
}

.features {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.spot-footer {
  padding: 20px;
  border-top: 1px solid #e9ecef;
}

.no-results {
  background: white;
  border-radius: 12px;
  box-shadow: 0 4px 12px rgba(0,0,0,0.05);
}

.booking-summary {
  padding: 20px 0;
}

.detail-group {
  margin-bottom: 20px;
}

.detail-group p {
  margin-bottom: 8px;
  color: #6c757d;
}

.cost-breakdown {
  background: #f8f9fa;
  border-radius: 8px;
  padding: 20px;
  margin: 20px 0;
}

.cost-item {
  display: flex;
  justify-content: space-between;
  margin-bottom: 8px;
}

.cost-item:last-child {
  margin-bottom: 0;
}

.cost-item.total {
  border-top: 1px solid #dee2e6;
  padding-top: 8px;
  margin-top: 8px;
}

.payment-method, .booking-notes {
  margin: 20px 0;
}

.payment-method h6, .booking-notes h6 {
  color: #2c3e50;
  font-weight: 600;
  margin-bottom: 10px;
}

@media (max-width: 768px) {
  .booking-header {
    text-align: center;
  }
  
  .booking-header .col-md-6:last-child {
    text-align: center !important;
    margin-top: 15px;
  }

  .results-header {
    flex-direction: column;
    align-items: stretch;
    gap: 15px;
  }

  .sort-options select {
    width: 100%;
  }

  .spot-header {
    flex-direction: column;
    align-items: stretch;
  }

  .spot-price {
    text-align: left;
    margin-top: 10px;
  }
}
</style>
