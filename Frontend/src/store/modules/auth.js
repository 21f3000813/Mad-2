import axios from 'axios'

const state = {
  user: null,
  token: null,
  isAuthenticated: false
}

const mutations = {
  SET_USER(state, user) {
    state.user = user
  },
  
  SET_TOKEN(state, token) {
    state.token = token
    state.isAuthenticated = !!token
  },
  
  LOGOUT(state) {
    state.user = null
    state.token = null
    state.isAuthenticated = false
  }
}

const actions = {
  async login({ commit, dispatch }, credentials) {
    try {
      dispatch('setLoading', true, { root: true })
      
      const response = await axios.post('/auth/login', credentials)
      
      if (response.data.success) {
        const { user, token } = response.data.data
        
        // Store in state
        commit('SET_USER', user)
        commit('SET_TOKEN', token)
        
        // Store in localStorage
        localStorage.setItem('token', token)
        localStorage.setItem('user', JSON.stringify(user))
        
        dispatch('setSuccess', 'Login successful!', { root: true })
        return { success: true, user }
      }
    } catch (error) {
      const message = error.response?.data?.message || 'Login failed'
      dispatch('setError', message, { root: true })
      return { success: false, message }
    } finally {
      dispatch('setLoading', false, { root: true })
    }
  },
  
  async register({ commit, dispatch }, userData) {
    try {
      dispatch('setLoading', true, { root: true })
      
      const response = await axios.post('/auth/register', userData)
      
      if (response.data.success) {
        const { user, token } = response.data.data
        
        // Store in state
        commit('SET_USER', user)
        commit('SET_TOKEN', token)
        
        // Store in localStorage
        localStorage.setItem('token', token)
        localStorage.setItem('user', JSON.stringify(user))
        
        dispatch('setSuccess', 'Registration successful!', { root: true })
        return { success: true, user }
      }
    } catch (error) {
      const message = error.response?.data?.message || 'Registration failed'
      dispatch('setError', message, { root: true })
      return { success: false, message }
    } finally {
      dispatch('setLoading', false, { root: true })
    }
  },
  
  async verifyToken({ commit, dispatch }) {
    const token = localStorage.getItem('token')
    const user = localStorage.getItem('user')
    
    if (!token || !user) {
      return false
    }
    
    try {
      // Set token first
      commit('SET_TOKEN', token)
      commit('SET_USER', JSON.parse(user))
      
      // Verify with server
      const response = await axios.get('/auth/verify')
      
      if (response.data.success) {
        commit('SET_USER', response.data.data.user)
        return true
      } else {
        dispatch('logout')
        return false
      }
    } catch (error) {
      dispatch('logout')
      return false
    }
  },
  
  async updateProfile({ commit, dispatch }, profileData) {
    try {
      dispatch('setLoading', true, { root: true })
      
      const response = await axios.put('/auth/profile', profileData)
      
      if (response.data.success) {
        commit('SET_USER', response.data.data)
        localStorage.setItem('user', JSON.stringify(response.data.data))
        
        dispatch('setSuccess', 'Profile updated successfully!', { root: true })
        return { success: true }
      }
    } catch (error) {
      const message = error.response?.data?.message || 'Profile update failed'
      dispatch('setError', message, { root: true })
      return { success: false, message }
    } finally {
      dispatch('setLoading', false, { root: true })
    }
  },
  
  async changePassword({ dispatch }, passwordData) {
    try {
      dispatch('setLoading', true, { root: true })
      
      const response = await axios.post('/auth/change-password', passwordData)
      
      if (response.data.success) {
        dispatch('setSuccess', 'Password changed successfully!', { root: true })
        return { success: true }
      }
    } catch (error) {
      const message = error.response?.data?.message || 'Password change failed'
      dispatch('setError', message, { root: true })
      return { success: false, message }
    } finally {
      dispatch('setLoading', false, { root: true })
    }
  },
  
  logout({ commit }) {
    commit('LOGOUT')
    localStorage.removeItem('token')
    localStorage.removeItem('user')
  }
}

const getters = {
  user: state => state.user,
  token: state => state.token,
  isAuthenticated: state => state.isAuthenticated,
  isAdmin: state => state.user && state.user.role === 'admin',
  isUser: state => state.user && state.user.role === 'user'
}

export default {
  namespaced: true,
  state,
  mutations,
  actions,
  getters
}
