import { defineStore } from 'pinia'
import { ref } from 'vue'
import api from '../api/client'
import type { GrammarData, Production } from '../types'

export const useGrammarStore = defineStore('grammar', () => {
  const grammars = ref<GrammarData[]>([])
  const currentGrammar = ref<GrammarData | null>(null)
  const loading = ref(false)

  async function fetchGrammars() {
    loading.value = true
    try {
      const res = await api.get('/grammars')
      grammars.value = res.data
    } finally {
      loading.value = false
    }
  }

  async function fetchGrammar(id: number) {
    loading.value = true
    try {
      const res = await api.get(`/grammars/${id}`)
      currentGrammar.value = res.data
    } finally {
      loading.value = false
    }
  }

  async function createGrammar(data: { name: string; description: string; start_symbol: string; rules: Production[] }) {
    const res = await api.post('/grammars', data)
    currentGrammar.value = res.data
    await fetchGrammars()
    return res.data
  }

  async function updateGrammar(id: number, data: any) {
    const res = await api.put(`/grammars/${id}`, data)
    currentGrammar.value = res.data
    await fetchGrammars()
    return res.data
  }

  async function deleteGrammar(id: number) {
    await api.delete(`/grammars/${id}`)
    if (currentGrammar.value?.id === id) {
      currentGrammar.value = null
    }
    await fetchGrammars()
  }

  async function generateCNF(id: number) {
    const res = await api.post(`/grammars/${id}/cnf`)
    return res.data
  }

  return { grammars, currentGrammar, loading, fetchGrammars, fetchGrammar, createGrammar, updateGrammar, deleteGrammar, generateCNF }
})
