import { createStore } from 'vuex'
import auth from './modules/auth'
import admin from './modules/admin'
import user from './modules/user'
import lots from './modules/lots'

export default createStore({
  modules: {
    auth,
    admin,
    user,
    lots
  },
  
  state: {
    loading: false,
    error: null,
    success: null
  },
  
  mutations: {
    SET_LOADING(state, loading) {
      state.loading = loading
    },
    
    SET_ERROR(state, error) {
      state.error = error
    },
    
    SET_SUCCESS(state, success) {
      state.success = success
    },
    
    CLEAR_MESSAGES(state) {
      state.error = null
      state.success = null
    }
  },
  
  actions: {
    setLoading({ commit }, loading) {
      commit('SET_LOADING', loading)
    },
    
    setError({ commit }, error) {
      commit('SET_ERROR', error)
      // Auto clear error after 5 seconds
      setTimeout(() => {
        commit('SET_ERROR', null)
      }, 5000)
    },
    
    setSuccess({ commit }, success) {
      commit('SET_SUCCESS', success)
      // Auto clear success after 3 seconds
      setTimeout(() => {
        commit('SET_SUCCESS', null)
      }, 3000)
    },
    
    clearMessages({ commit }) {
      commit('CLEAR_MESSAGES')
    }
  },
  
  getters: {
    loading: state => state.loading,
    error: state => state.error,
    success: state => state.success
  }
})
