import axios from 'axios'

const state = {
  stats: {
    totalSpots: 0,
    availableSpots: 0,
    occupiedSpots: 0,
    totalLots: 0,
    totalUsers: 0,
    totalReservations: 0,
    revenue: 0
  },
  reservations: [],
  users: [],
  lots: []
}

const getters = {
  stats: (state) => state.stats || {
    totalSpots: 0,
    availableSpots: 0,
    occupiedSpots: 0,
    totalLots: 0,
    totalUsers: 0,
    totalReservations: 0,
    revenue: 0
  },
  reservations: (state) => state.reservations || [],
  users: (state) => state.users || [],
  lots: (state) => state.lots || []
}

const mutations = {
  SET_STATS(state, stats) {
    state.stats = { ...state.stats, ...stats }
  },
  SET_RESERVATIONS(state, reservations) {
    state.reservations = reservations || []
  },
  SET_USERS(state, users) {
    state.users = users || []
  },
  SET_LOTS(state, lots) {
    state.lots = lots || []
  },
  UPDATE_RESERVATION(state, updatedReservation) {
    const index = state.reservations.findIndex(r => r.id === updatedReservation.id)
    if (index !== -1) {
      state.reservations.splice(index, 1, updatedReservation)
    }
  },
  REMOVE_RESERVATION(state, reservationId) {
    state.reservations = state.reservations.filter(r => r.id !== reservationId)
  }
}

const actions = {
  async fetchStats({ commit }) {
    try {
      const response = await axios.get('/admin/stats')
      commit('SET_STATS', response.data)
      return response.data
    } catch (error) {
      console.error('Error fetching admin stats:', error)
      // Return default stats if API fails
      const defaultStats = {
        totalSpots: 0,
        availableSpots: 0,
        occupiedSpots: 0,
        totalLots: 0,
        totalUsers: 0,
        totalReservations: 0,
        revenue: 0
      }
      commit('SET_STATS', defaultStats)
      return defaultStats
    }
  },

  async fetchAllReservations({ commit }) {
    try {
      const response = await axios.get('/admin/reservations')
      commit('SET_RESERVATIONS', response.data)
      return response.data
    } catch (error) {
      console.error('Error fetching reservations:', error)
      commit('SET_RESERVATIONS', [])
      return []
    }
  },

  async fetchAllUsers({ commit }) {
    try {
      const response = await axios.get('/admin/users')
      commit('SET_USERS', response.data)
      return response.data
    } catch (error) {
      console.error('Error fetching users:', error)
      commit('SET_USERS', [])
      return []
    }
  },

  async fetchAllLots({ commit }) {
    try {
      const response = await axios.get('/admin/lots')
      if (response.data.success) {
        commit('SET_LOTS', response.data.data)
        return response.data.data
      } else {
        commit('SET_LOTS', [])
        return []
      }
    } catch (error) {
      console.error('Error fetching lots:', error)
      commit('SET_LOTS', [])
      return []
    }
  },

  // Alias for fetchAllLots to match LotManager expectations
  async fetchLots({ dispatch }) {
    return await dispatch('fetchAllLots')
  },

  async createLot({ commit, dispatch }, lotData) {
    try {
      // Map frontend form data to backend API format
      const backendData = {
        name: lotData.name,
        prime_location_name: lotData.name, // Use name as prime location if not provided
        address: lotData.address,
        pin_code: '400001', // Default pin code if not provided
        price_per_hour: lotData.hourly_rate,
        number_of_spots: lotData.total_spots,
        description: lotData.description || '',
        latitude: null,
        longitude: null
      }
      
      const response = await axios.post('/admin/lots', backendData)
      if (response.data.success) {
        // Refresh the lots list after creating
        await dispatch('fetchAllLots')
        return { success: true, data: response.data.data }
      } else {
        return { success: false, message: response.data.message }
      }
    } catch (error) {
      console.error('Error creating lot:', error)
      return { success: false, message: error.response?.data?.message || 'Failed to create lot' }
    }
  },

  async updateLot({ commit, dispatch }, { id, data }) {
    try {
      // Map frontend form data to backend API format for updates too
      const backendData = {
        name: data.name,
        prime_location_name: data.name, // Use name as prime location if not provided
        address: data.address,
        pin_code: '400001', // Default pin code if not provided
        price_per_hour: data.hourly_rate,
        number_of_spots: data.total_spots,
        description: data.description || '',
        latitude: null,
        longitude: null
      }
      
      const response = await axios.put(`/admin/lots/${id}`, backendData)
      if (response.data.success) {
        // Refresh the lots list after updating
        await dispatch('fetchAllLots')
        return { success: true, data: response.data.data }
      } else {
        return { success: false, message: response.data.message }
      }
    } catch (error) {
      console.error('Error updating lot:', error)
      return { success: false, message: error.response?.data?.message || 'Failed to update lot' }
    }
  },

  async deleteLot({ commit, dispatch }, lotId) {
    try {
      const response = await axios.delete(`/admin/lots/${lotId}`)
      if (response.data.success) {
        // Refresh the lots list after deleting
        await dispatch('fetchAllLots')
        return { success: true }
      } else {
        return { success: false, message: response.data.message }
      }
    } catch (error) {
      console.error('Error deleting lot:', error)
      return { success: false, message: error.response?.data?.message || 'Failed to delete lot' }
    }
  },

  async toggleLotStatus({ commit, dispatch }, { lotId, status }) {
    try {
      const response = await axios.put(`/admin/lots/${lotId}`, { is_active: status })
      if (response.data.success) {
        // Refresh the lots list after toggling status
        await dispatch('fetchAllLots')
        return { success: true, data: response.data.data }
      } else {
        return { success: false, message: response.data.message }
      }
    } catch (error) {
      console.error('Error toggling lot status:', error)
      return { success: false, message: error.response?.data?.message || 'Failed to toggle lot status' }
    }
  },

  async fetchLotSpots({ commit }, lotId) {
    try {
      const response = await axios.get(`/admin/lots/${lotId}/spots`)
      if (response.data.success) {
        return response.data.data
      } else {
        return []
      }
    } catch (error) {
      console.error('Error fetching lot spots:', error)
      return []
    }
  },

  async updateSpotStatus({ commit }, { spotId, status }) {
    try {
      const response = await axios.put(`/admin/spots/${spotId}`, { status })
      if (response.data.success) {
        return { success: true, data: response.data.data }
      } else {
        return { success: false, message: response.data.message }
      }
    } catch (error) {
      console.error('Error updating spot status:', error)
      return { success: false, message: error.response?.data?.message || 'Failed to update spot status' }
    }
  },

  async cancelReservation({ commit, dispatch }, reservationId) {
    try {
      await axios.post(`/admin/reservations/${reservationId}/cancel`)
      commit('REMOVE_RESERVATION', reservationId)
      // Refresh stats after cancelling reservation
      await dispatch('fetchStats')
      return true
    } catch (error) {
      console.error('Error cancelling reservation:', error)
      throw error
    }
  },

  async updateReservationStatus({ commit, dispatch }, { reservationId, status }) {
    try {
      const response = await axios.put(`/admin/reservations/${reservationId}`, {
        status
      })
      commit('UPDATE_RESERVATION', response.data)
      // Refresh stats after updating reservation
      await dispatch('fetchStats')
      return response.data
    } catch (error) {
      console.error('Error updating reservation status:', error)
      throw error
    }
  }
}

export default {
  namespaced: true,
  state,
  getters,
  mutations,
  actions
}
