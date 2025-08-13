<template>
  <div class="lot-manager">
    <!-- Header -->
    <div class="manager-header">
      <div class="container-fluid">
        <div class="row align-items-center">
          <div class="col-md-6">
            <h2 class="mb-0">
              <i class="fas fa-building me-2"></i>
              Parking Lot Management
            </h2>
            <p class="text-muted mb-0">Manage parking lots and spots</p>
          </div>
          <div class="col-md-6 text-end">
            <button @click="showAddLotModal" class="btn btn-primary">
              <i class="fas fa-plus me-2"></i>
              Add New Lot
            </button>
          </div>
        </div>
      </div>
    </div>

    <!-- Filters -->
    <div class="container-fluid mt-4">
      <div class="row">
        <div class="col-md-12">
          <div class="filter-card">
            <div class="row g-3">
              <div class="col-md-3">
                <input
                  v-model="filters.search"
                  type="text"
                  class="form-control"
                  placeholder="Search lots..."
                />
              </div>
              <div class="col-md-2">
                <select v-model="filters.status" class="form-select">
                  <option value="">All Status</option>
                  <option value="active">Active</option>
                  <option value="inactive">Inactive</option>
                </select>
              </div>
              <div class="col-md-2">
                <select v-model="filters.capacity" class="form-select">
                  <option value="">All Capacities</option>
                  <option value="small">Small (1-20)</option>
                  <option value="medium">Medium (21-50)</option>
                  <option value="large">Large (50+)</option>
                </select>
              </div>
              <div class="col-md-3">
                <button @click="applyFilters" class="btn btn-outline-primary me-2">
                  <i class="fas fa-filter me-2"></i>
                  Apply Filters
                </button>
                <button @click="clearFilters" class="btn btn-outline-secondary">
                  <i class="fas fa-times me-2"></i>
                  Clear
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Parking Lots Grid -->
    <div class="container-fluid mt-4">
      <div class="row g-4">
        <div
          v-for="lot in filteredLots"
          :key="lot.id"
          class="col-xl-4 col-lg-6 col-md-12"
        >
          <div class="lot-card">
            <div class="lot-header">
              <div class="lot-status">
                <span :class="getStatusClass(lot.status)">
                  {{ lot.status }}
                </span>
              </div>
              <div class="lot-actions">
                <button
                  @click="editLot(lot)"
                  class="btn btn-sm btn-outline-primary me-2"
                  title="Edit Lot"
                >
                  <i class="fas fa-edit"></i>
                </button>
                <button
                  @click="toggleLotStatus(lot)"
                  class="btn btn-sm btn-outline-warning me-2"
                  :title="lot.status === 'active' ? 'Deactivate' : 'Activate'"
                >
                  <i :class="lot.status === 'active' ? 'fas fa-pause' : 'fas fa-play'"></i>
                </button>
                <button
                  @click="deleteLot(lot.id)"
                  class="btn btn-sm btn-outline-danger"
                  title="Delete Lot"
                >
                  <i class="fas fa-trash"></i>
                </button>
              </div>
            </div>

            <div class="lot-content">
              <h5 class="lot-name">{{ lot.name }}</h5>
              <p class="lot-address">
                <i class="fas fa-map-marker-alt me-2"></i>
                {{ lot.address }}
              </p>

              <div class="lot-stats">
                <div class="stat-item">
                  <div class="stat-icon">
                    <i class="fas fa-car"></i>
                  </div>
                  <div class="stat-details">
                    <h6>{{ lot.total_spots }}</h6>
                    <p>Total Spots</p>
                  </div>
                </div>

                <div class="stat-item">
                  <div class="stat-icon available">
                    <i class="fas fa-check-circle"></i>
                  </div>
                  <div class="stat-details">
                    <h6>{{ lot.available_spots }}</h6>
                    <p>Available</p>
                  </div>
                </div>

                <div class="stat-item">
                  <div class="stat-icon occupied">
                    <i class="fas fa-times-circle"></i>
                  </div>
                  <div class="stat-details">
                    <h6>{{ lot.total_spots - lot.available_spots }}</h6>
                    <p>Occupied</p>
                  </div>
                </div>
              </div>

              <div class="lot-pricing">
                <div class="price-item">
                  <span class="price-label">Hourly Rate:</span>
                  <span class="price-value">₹{{ lot.hourly_rate }}</span>
                </div>
                <div class="price-item">
                  <span class="price-label">Today's Revenue:</span>
                  <span class="price-value">${{ lot.daily_revenue || 0 }}</span>
                </div>
              </div>

              <div class="lot-footer">
                <button
                  @click="manageSpots(lot)"
                  class="btn btn-outline-primary w-100"
                >
                  <i class="fas fa-cogs me-2"></i>
                  Manage Spots
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- No lots found -->
      <div v-if="filteredLots.length === 0" class="no-lots">
        <div class="text-center py-5">
          <i class="fas fa-building fa-3x text-muted mb-3"></i>
          <h5 class="text-muted">No parking lots found</h5>
          <p class="text-muted">Create your first parking lot to get started</p>
          <button @click="showAddLotModal" class="btn btn-primary">
            <i class="fas fa-plus me-2"></i>
            Add New Lot
          </button>
        </div>
      </div>
    </div>

    <!-- Add/Edit Lot Modal -->
    <div
      class="modal fade"
      id="lotModal"
      tabindex="-1"
      ref="lotModal"
    >
      <div class="modal-dialog modal-lg">
        <div class="modal-content">
          <div class="modal-header">
            <h5 class="modal-title">
              <i class="fas fa-building me-2"></i>
              {{ editMode ? 'Edit Parking Lot' : 'Add New Parking Lot' }}
            </h5>
            <button
              type="button"
              class="btn-close"
              data-bs-dismiss="modal"
            ></button>
          </div>
          <div class="modal-body">
            <form @submit.prevent="saveLot">
              <div class="row g-3">
                <div class="col-md-6">
                  <label class="form-label">Lot Name *</label>
                  <input
                    v-model="lotForm.name"
                    type="text"
                    class="form-control"
                    placeholder="Enter lot name"
                    required
                  />
                </div>

                <div class="col-md-6">
                  <label class="form-label">Total Spots *</label>
                  <input
                    v-model.number="lotForm.total_spots"
                    type="number"
                    class="form-control"
                    min="1"
                    placeholder="Number of spots"
                    required
                  />
                </div>

                <div class="col-md-12">
                  <label class="form-label">Address *</label>
                  <textarea
                    v-model="lotForm.address"
                    class="form-control"
                    rows="2"
                    placeholder="Enter full address"
                    required
                  ></textarea>
                </div>

                <div class="col-md-6">
                  <label class="form-label">Hourly Rate (₹) *</label>
                  <input
                    v-model.number="lotForm.hourly_rate"
                    type="number"
                    step="0.01"
                    min="0"
                    class="form-control"
                    placeholder="0.00"
                    required
                  />
                </div>

                <div class="col-md-6">
                  <label class="form-label">Status</label>
                  <select v-model="lotForm.status" class="form-select">
                    <option value="active">Active</option>
                    <option value="inactive">Inactive</option>
                  </select>
                </div>

                <div class="col-md-12">
                  <label class="form-label">Description</label>
                  <textarea
                    v-model="lotForm.description"
                    class="form-control"
                    rows="3"
                    placeholder="Optional description"
                  ></textarea>
                </div>
              </div>

              <div class="modal-footer">
                <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">
                  Cancel
                </button>
                <button type="submit" class="btn btn-primary">
                  {{ editMode ? 'Update Lot' : 'Create Lot' }}
                </button>
              </div>
            </form>
          </div>
        </div>
      </div>
    </div>

    <!-- Spot Management Modal -->
    <div
      class="modal fade"
      id="spotsModal"
      tabindex="-1"
      ref="spotsModal"
    >
      <div class="modal-dialog modal-xl">
        <div class="modal-content">
          <div class="modal-header">
            <h5 class="modal-title">
              <i class="fas fa-cogs me-2"></i>
              Manage Spots - {{ selectedLot?.name }}
            </h5>
            <button
              type="button"
              class="btn-close"
              data-bs-dismiss="modal"
            ></button>
          </div>
          <div class="modal-body">
            <div class="spots-grid">
              <div
                v-for="spot in lotSpots"
                :key="spot.id"
                class="spot-card"
                :class="getSpotClass(spot.status)"
                @click="toggleSpotStatus(spot)"
              >
                <div class="spot-number">{{ spot.spot_number }}</div>
                <div class="spot-status">{{ spot.status }}</div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { mapState, mapActions, mapGetters } from 'vuex'

export default {
  name: 'LotManager',
  data() {
    return {
      filters: {
        search: '',
        status: '',
        capacity: ''
      },
      editMode: false,
      selectedLot: null,
      lotForm: {
        name: '',
        address: '',
        total_spots: '',
        hourly_rate: '',
        status: 'active',
        description: ''
      },
      lotSpots: []
    }
  },
  computed: {
    ...mapState('admin', ['lots']),
    filteredLots() {
      let filtered = [...this.lots]

      if (this.filters.search) {
        filtered = filtered.filter(lot =>
          lot.name.toLowerCase().includes(this.filters.search.toLowerCase()) ||
          lot.address.toLowerCase().includes(this.filters.search.toLowerCase())
        )
      }

      if (this.filters.status) {
        filtered = filtered.filter(lot => lot.status === this.filters.status)
      }

      if (this.filters.capacity) {
        filtered = filtered.filter(lot => {
          const spots = lot.total_spots
          switch (this.filters.capacity) {
            case 'small': return spots <= 20
            case 'medium': return spots > 20 && spots <= 50
            case 'large': return spots > 50
            default: return true
          }
        })
      }

      return filtered
    }
  },
  async mounted() {
    await this.loadLots()
  },
  methods: {
    ...mapActions('admin', [
      'fetchLots',
      'createLot',
      'updateLot',
      'deleteLot',
      'toggleLotStatus',
      'fetchLotSpots',
      'updateSpotStatus'
    ]),

    async loadLots() {
      try {
        await this.fetchLots()
      } catch (error) {
        console.error('Error loading lots:', error)
      }
    },

    showAddLotModal() {
      this.editMode = false
      this.resetLotForm()
      const modal = new bootstrap.Modal(this.$refs.lotModal)
      modal.show()
    },

    editLot(lot) {
      this.editMode = true
      this.selectedLot = lot
      this.lotForm = { ...lot }
      const modal = new bootstrap.Modal(this.$refs.lotModal)
      modal.show()
    },

    async saveLot() {
      try {
        if (this.editMode) {
          await this.updateLot({
            id: this.selectedLot.id,
            data: this.lotForm
          })
        } else {
          await this.createLot(this.lotForm)
        }

        const modal = bootstrap.Modal.getInstance(this.$refs.lotModal)
        modal.hide()
        
        await this.loadLots()
        alert(
          this.editMode ? 'Lot updated successfully!' : 'Lot created successfully!'
        )
      } catch (error) {
        console.error('Error saving lot:', error)
        alert('Failed to save lot')
      }
    },

    async deleteLot(lotId) {
      if (confirm('Are you sure you want to delete this lot? This action cannot be undone.')) {
        try {
          const result = await this.$store.dispatch('admin/deleteLot', lotId)
          if (result.success !== false) {
            await this.loadLots()
            alert('Lot deleted successfully!')
          } else {
            alert(result.message || 'Failed to delete lot')
          }
        } catch (error) {
          console.error('Error deleting lot:', error)
          alert('Failed to delete lot')
        }
      }
    },

    async toggleLotStatus(lot) {
      try {
        const result = await this.$store.dispatch('admin/toggleLotStatus', { 
          lotId: lot.id, 
          status: !lot.is_active 
        })
        if (result.success !== false) {
          await this.loadLots()
          alert(`Lot ${lot.is_active ? 'deactivated' : 'activated'} successfully!`)
        } else {
          alert(result.message || 'Failed to update lot status')
        }
      } catch (error) {
        console.error('Error toggling lot status:', error)
        alert('Failed to update lot status')
      }
    },

    async manageSpots(lot) {
      this.selectedLot = lot
      try {
        this.lotSpots = await this.fetchLotSpots(lot.id)
        const modal = new bootstrap.Modal(this.$refs.spotsModal)
        modal.show()
      } catch (error) {
        console.error('Error loading spots:', error)
        alert('Failed to load spots')
      }
    },

    async toggleSpotStatus(spot) {
      if (spot.status === 'occupied') {
        alert('Cannot modify occupied spots')
        return
      }

      try {
        const newStatus = spot.status === 'available' ? 'maintenance' : 'available'
        await this.updateSpotStatus({
          spotId: spot.id,
          status: newStatus
        })
        
        // Refresh spots
        this.lotSpots = await this.fetchLotSpots(this.selectedLot.id)
        await this.loadLots() // Refresh lot data
      } catch (error) {
        console.error('Error updating spot status:', error)
        alert('Failed to update spot status')
      }
    },

    resetLotForm() {
      this.lotForm = {
        name: '',
        address: '',
        total_spots: '',
        hourly_rate: '',
        status: 'active',
        description: ''
      }
    },

    applyFilters() {
      // Filters are applied automatically via computed property
      alert('Filters applied')
    },

    clearFilters() {
      this.filters = {
        search: '',
        status: '',
        capacity: ''
      }
    },

    getStatusClass(status) {
      const classes = {
        'active': 'badge bg-success',
        'inactive': 'badge bg-secondary'
      }
      return classes[status] || 'badge bg-secondary'
    },

    getSpotClass(status) {
      const classes = {
        'available': 'spot-available',
        'occupied': 'spot-occupied',
        'maintenance': 'spot-maintenance'
      }
      return classes[status] || ''
    }
  }
}
</script>

<style scoped>
.lot-manager {
  min-height: 100vh;
  background: #f8f9fa;
}

.manager-header {
  background: white;
  padding: 20px 0;
  box-shadow: 0 2px 4px rgba(0,0,0,0.1);
}

.manager-header h2 {
  color: #2c3e50;
  font-weight: 600;
}

.filter-card {
  background: white;
  border-radius: 12px;
  padding: 20px;
  box-shadow: 0 4px 12px rgba(0,0,0,0.05);
}

.lot-card {
  background: white;
  border-radius: 12px;
  box-shadow: 0 4px 12px rgba(0,0,0,0.05);
  overflow: hidden;
  transition: transform 0.3s ease;
}

.lot-card:hover {
  transform: translateY(-5px);
}

.lot-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 20px 20px 0;
}

.lot-content {
  padding: 20px;
}

.lot-name {
  color: #2c3e50;
  font-weight: 600;
  margin-bottom: 10px;
}

.lot-address {
  color: #6c757d;
  margin-bottom: 20px;
}

.lot-stats {
  display: flex;
  justify-content: space-between;
  margin-bottom: 20px;
}

.stat-item {
  text-align: center;
}

.stat-icon {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  background: #007bff;
  display: flex;
  align-items: center;
  justify-content: center;
  margin: 0 auto 8px;
}

.stat-icon.available {
  background: #28a745;
}

.stat-icon.occupied {
  background: #dc3545;
}

.stat-icon i {
  color: white;
  font-size: 18px;
}

.stat-details h6 {
  font-weight: 600;
  margin-bottom: 2px;
  color: #2c3e50;
}

.stat-details p {
  font-size: 0.8rem;
  color: #6c757d;
  margin-bottom: 0;
}

.lot-pricing {
  background: #f8f9fa;
  border-radius: 8px;
  padding: 15px;
  margin-bottom: 20px;
}

.price-item {
  display: flex;
  justify-content: space-between;
  margin-bottom: 8px;
}

.price-item:last-child {
  margin-bottom: 0;
}

.price-label {
  color: #6c757d;
  font-size: 0.9rem;
}

.price-value {
  color: #2c3e50;
  font-weight: 600;
}

.no-lots {
  grid-column: 1 / -1;
}

.spots-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(100px, 1fr));
  gap: 15px;
  padding: 20px 0;
}

.spot-card {
  background: white;
  border: 2px solid #e9ecef;
  border-radius: 8px;
  padding: 20px;
  text-align: center;
  cursor: pointer;
  transition: all 0.3s ease;
}

.spot-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0,0,0,0.1);
}

.spot-available {
  border-color: #28a745;
  background: #f8fff9;
}

.spot-occupied {
  border-color: #dc3545;
  background: #fff8f8;
  cursor: not-allowed;
}

.spot-maintenance {
  border-color: #ffc107;
  background: #fffdf7;
}

.spot-number {
  font-size: 1.2rem;
  font-weight: 600;
  color: #2c3e50;
  margin-bottom: 5px;
}

.spot-status {
  font-size: 0.8rem;
  text-transform: uppercase;
  font-weight: 500;
}

.spot-available .spot-status {
  color: #28a745;
}

.spot-occupied .spot-status {
  color: #dc3545;
}

.spot-maintenance .spot-status {
  color: #ffc107;
}

@media (max-width: 768px) {
  .manager-header {
    text-align: center;
  }
  
  .manager-header .col-md-6:last-child {
    text-align: center !important;
    margin-top: 15px;
  }

  .lot-stats {
    flex-direction: column;
    gap: 15px;
  }

  .stat-item {
    display: flex;
    align-items: center;
    text-align: left;
  }

  .stat-icon {
    margin: 0 15px 0 0;
  }

  .spots-grid {
    grid-template-columns: repeat(auto-fill, minmax(80px, 1fr));
  }
}
</style>
