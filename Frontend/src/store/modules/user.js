import axios from 'axios'

const state = {
  dashboardData: null,
  reservations: [],
  history: null,
  availableLots: []
}

const mutations = {
  SET_DASHBOARD_DATA(state, data) {
    state.dashboardData = data
  },
  
  SET_RESERVATIONS(state, reservations) {
    state.reservations = Array.isArray(reservations) ? reservations : []
  },
  
  SET_HISTORY(state, history) {
    state.history = history
  },
  
  SET_AVAILABLE_LOTS(state, lots) {
    state.availableLots = lots
  },
  
  ADD_RESERVATION(state, reservation) {
    if (!Array.isArray(state.reservations)) {
      state.reservations = []
    }
    state.reservations.unshift(reservation)
  },
  
  UPDATE_RESERVATION(state, updatedReservation) {
    const index = state.reservations.findIndex(res => res.id === updatedReservation.id)
    if (index !== -1) {
      state.reservations.splice(index, 1, updatedReservation)
    }
  }
}

const actions = {
  async fetchDashboardData({ commit, dispatch }) {
    try {
      dispatch('setLoading', true, { root: true })
      
      const response = await axios.get('/api/user/stats')
      
      if (response.data.success) {
        commit('SET_DASHBOARD_DATA', response.data.data)
        return { success: true, data: response.data.data }
      }
    } catch (error) {
      const message = error.response?.data?.message || 'Failed to fetch dashboard data'
      dispatch('setError', message, { root: true })
      return { success: false, message }
    } finally {
      dispatch('setLoading', false, { root: true })
    }
  },
  
  async fetchAvailableLots({ commit, dispatch }) {
    try {
      const response = await axios.get('/user/lots')
      
      if (response.data.success) {
        commit('SET_AVAILABLE_LOTS', response.data.data)
        return { success: true, data: response.data.data }
      }
    } catch (error) {
      const message = error.response?.data?.message || 'Failed to fetch available lots'
      dispatch('setError', message, { root: true })
      return { success: false, message }
    }
  },
  
  async createReservation({ commit, dispatch }, reservationData) {
    try {
      dispatch('setLoading', true, { root: true })
      
      const response = await axios.post('/user/reservations', reservationData)
      
      if (response.data.success) {
        commit('ADD_RESERVATION', response.data.data)
        dispatch('setSuccess', 'Reservation created successfully!', { root: true })
        return { success: true, data: response.data.data }
      }
    } catch (error) {
      const message = error.response?.data?.message || 'Failed to create reservation'
      dispatch('setError', message, { root: true })
      return { success: false, message }
    } finally {
      dispatch('setLoading', false, { root: true })
    }
  },
  
  async checkinReservation({ commit, dispatch }, { reservationId, vehicleNumber }) {
    try {
      dispatch('setLoading', true, { root: true })
      
      const response = await axios.post(`/user/reservations/${reservationId}/checkin`, {
        vehicle_number: vehicleNumber
      })
      
      if (response.data.success) {
        commit('UPDATE_RESERVATION', response.data.data)
        dispatch('setSuccess', 'Checked in successfully!', { root: true })
        return { success: true, data: response.data.data }
      }
    } catch (error) {
      const message = error.response?.data?.message || 'Failed to check in'
      dispatch('setError', message, { root: true })
      return { success: false, message }
    } finally {
      dispatch('setLoading', false, { root: true })
    }
  },
  
  async checkoutReservation({ commit, dispatch }, reservationId) {
    try {
      dispatch('setLoading', true, { root: true })
      
      const response = await axios.post(`/user/reservations/${reservationId}/checkout`)
      
      if (response.data.success) {
        commit('UPDATE_RESERVATION', response.data.data)
        dispatch('setSuccess', 'Checked out successfully!', { root: true })
        return { success: true, data: response.data.data }
      }
    } catch (error) {
      const message = error.response?.data?.message || 'Failed to check out'
      dispatch('setError', message, { root: true })
      return { success: false, message }
    } finally {
      dispatch('setLoading', false, { root: true })
    }
  },
  
  async cancelReservation({ commit, dispatch }, reservationId) {
    try {
      dispatch('setLoading', true, { root: true })
      
      const response = await axios.post(`/user/reservations/${reservationId}/cancel`)
      
      if (response.data.success) {
        commit('UPDATE_RESERVATION', response.data.data)
        dispatch('setSuccess', 'Reservation cancelled successfully!', { root: true })
        return { success: true, data: response.data.data }
      }
    } catch (error) {
      const message = error.response?.data?.message || 'Failed to cancel reservation'
      dispatch('setError', message, { root: true })
      return { success: false, message }
    } finally {
      dispatch('setLoading', false, { root: true })
    }
  },
  
  async fetchReservations({ commit, dispatch }, params = {}) {
    try {
      const response = await axios.get('/user/reservations', { params })
      
      if (response.data.success) {
        commit('SET_RESERVATIONS', response.data.data.reservations)
        return { success: true, data: response.data.data }
      }
    } catch (error) {
      const message = error.response?.data?.message || 'Failed to fetch reservations'
      dispatch('setError', message, { root: true })
      return { success: false, message }
    }
  },
  
  async fetchHistory({ commit, dispatch }, days = 30) {
    try {
      const response = await axios.get('/user/history', { params: { days } })
      
      if (response.data.success) {
        commit('SET_HISTORY', response.data.data)
        return { success: true, data: response.data.data }
      }
    } catch (error) {
      const message = error.response?.data?.message || 'Failed to fetch history'
      dispatch('setError', message, { root: true })
      return { success: false, message }
    }
  },
  
  async extendReservation({ commit, dispatch }, { reservationId, minutes }) {
    try {
      const response = await axios.post(`/user/reservations/${reservationId}/extend`, {
        minutes
      })
      
      if (response.data.success) {
        commit('UPDATE_RESERVATION', response.data.data)
        dispatch('setSuccess', `Reservation extended by ${minutes} minutes!`, { root: true })
        return { success: true, data: response.data.data }
      }
    } catch (error) {
      const message = error.response?.data?.message || 'Failed to extend reservation'
      dispatch('setError', message, { root: true })
      return { success: false, message }
    }
  },

  async fetchUserStats({ commit, dispatch }) {
    try {
      const response = await axios.get('/user/stats')
      
      if (response.data.success) {
        commit('SET_DASHBOARD_DATA', response.data.data)
        return { success: true, data: response.data.data }
      }
    } catch (error) {
      const message = error.response?.data?.message || 'Failed to fetch user stats'
      dispatch('setError', message, { root: true })
      return { success: false, message }
    }
  },

  async fetchUserReservations({ commit, dispatch }) {
    try {
      const response = await axios.get('/user/reservations')
      
      if (response.data.success) {
        commit('SET_RESERVATIONS', response.data.data)
        return { success: true, data: response.data.data }
      }
    } catch (error) {
      const message = error.response?.data?.message || 'Failed to fetch reservations'
      dispatch('setError', message, { root: true })
      return { success: false, message }
    }
  },

  async cancelUserReservation({ commit, dispatch, state }, reservationId) {
    try {
      const response = await axios.delete(`/user/reservations/${reservationId}`)
      
      if (response.data.success) {
        // Remove from state
        const reservations = state.reservations.filter(res => res.id !== reservationId)
        commit('SET_RESERVATIONS', reservations)
        dispatch('setSuccess', 'Reservation cancelled successfully!', { root: true })
        return { success: true }
      }
    } catch (error) {
      const message = error.response?.data?.message || 'Failed to cancel reservation'
      dispatch('setError', message, { root: true })
      return { success: false, message }
    }
  },

  async extendUserReservation({ commit, dispatch }, reservationId) {
    try {
      const response = await axios.post(`/user/reservations/${reservationId}/extend`, {
        minutes: 60 // Default extend by 1 hour
      })
      
      if (response.data.success) {
        commit('UPDATE_RESERVATION', response.data.data)
        dispatch('setSuccess', 'Reservation extended successfully!', { root: true })
        return { success: true, data: response.data.data }
      }
    } catch (error) {
      const message = error.response?.data?.message || 'Failed to extend reservation'
      dispatch('setError', message, { root: true })
      return { success: false, message }
    }
  },

  async searchParkingSpots({ dispatch }, searchData) {
    try {
      const response = await axios.post('/user/search', searchData)
      
      if (response.data.success) {
        return response.data.data
      }
    } catch (error) {
      const message = error.response?.data?.message || 'Failed to search parking spots'
      dispatch('setError', message, { root: true })
      throw new Error(message)
    }
  },

  // Initialize user data when they first login/register
  initializeUserData({ commit }) {
    commit('SET_DASHBOARD_DATA', null)
    commit('SET_RESERVATIONS', [])
    commit('SET_HISTORY', null)
    commit('SET_AVAILABLE_LOTS', [])
  }
}

const getters = {
  dashboardData: state => state.dashboardData,
  reservations: state => state.reservations || [],
  history: state => state.history,
  availableLots: state => state.availableLots || [],
  
  activeReservations: state => {
    const reservations = Array.isArray(state.reservations) ? state.reservations : []
    return reservations.filter(res => res && res.status === 'active')
  },
  reservedReservations: state => {
    const reservations = Array.isArray(state.reservations) ? state.reservations : []
    return reservations.filter(res => res && res.status === 'reserved')
  },
  completedReservations: state => {
    const reservations = Array.isArray(state.reservations) ? state.reservations : []
    return reservations.filter(res => res && res.status === 'completed')
  },
  
  // User stats for dashboard
  userStats: state => {
    const reservations = Array.isArray(state.reservations) ? state.reservations : []
    if (!state.dashboardData) {
      return {
        activeReservations: reservations.filter(res => res && res.status === 'active').length,
        totalReservations: reservations.length,
        totalSpent: 0,
        loyaltyPoints: 0
      }
    }
    return {
      activeReservations: reservations.filter(res => res && res.status === 'active').length,
      totalReservations: reservations.length,
      totalSpent: state.dashboardData.totalSpent || 0,
      loyaltyPoints: state.dashboardData.loyaltyPoints || 0
    }
  }
}

export default {
  namespaced: true,
  state,
  mutations,
  actions,
  getters
}
