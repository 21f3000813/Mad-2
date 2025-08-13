import axios from 'axios'

const state = {
  lots: [],
  currentLot: null
}

const mutations = {
  SET_LOTS(state, lots) {
    state.lots = lots
  },
  
  SET_CURRENT_LOT(state, lot) {
    state.currentLot = lot
  },
  
  UPDATE_LOT_AVAILABILITY(state, { lotId, availableSpots, occupiedSpots }) {
    const lot = state.lots.find(l => l.id === lotId)
    if (lot) {
      lot.available_spots = availableSpots
      lot.occupied_spots = occupiedSpots
      lot.utilization_rate = ((occupiedSpots / lot.number_of_spots) * 100).toFixed(2)
    }
  }
}

const actions = {
  async fetchLots({ commit, dispatch }) {
    try {
      const response = await axios.get('/user/lots')
      
      if (response.data.success) {
        commit('SET_LOTS', response.data.data)
        return { success: true, data: response.data.data }
      }
    } catch (error) {
      const message = error.response?.data?.message || 'Failed to fetch parking lots'
      dispatch('setError', message, { root: true })
      return { success: false, message }
    }
  },
  
  async fetchLotDetails({ commit, dispatch }, lotId) {
    try {
      const response = await axios.get(`/user/lots/${lotId}`)
      
      if (response.data.success) {
        commit('SET_CURRENT_LOT', response.data.data)
        return { success: true, data: response.data.data }
      }
    } catch (error) {
      const message = error.response?.data?.message || 'Failed to fetch lot details'
      dispatch('setError', message, { root: true })
      return { success: false, message }
    }
  },
  
  updateLotAvailability({ commit }, { lotId, availableSpots, occupiedSpots }) {
    commit('UPDATE_LOT_AVAILABILITY', { lotId, availableSpots, occupiedSpots })
  }
}

const getters = {
  lots: state => state.lots,
  currentLot: state => state.currentLot,
  
  availableLots: state => state.lots.filter(lot => lot.is_active && lot.available_spots > 0),
  totalLots: state => state.lots.length,
  totalAvailableSpots: state => state.lots.reduce((sum, lot) => sum + lot.available_spots, 0)
}

export default {
  namespaced: true,
  state,
  mutations,
  actions,
  getters
}
