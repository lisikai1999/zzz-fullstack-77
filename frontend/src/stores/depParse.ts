import { defineStore } from 'pinia'
import { ref } from 'vue'
import api from '../api/client'
import type { DepParseResult, Arc, ValidateResult } from '../types'

export const useDepParseStore = defineStore('depParse', () => {
  const result = ref<DepParseResult | null>(null)
  const currentStep = ref(0)
  const isPlaying = ref(false)
  const playbackSpeed = ref(600)
  const loading = ref(false)
  const error = ref<string | null>(null)
  const mode = ref<'oracle' | 'manual'>('oracle')
  const manualState = ref<any>(null)
  const lastValidation = ref<ValidateResult | null>(null)

  let playTimer: number | null = null

  async function parseWithOracle(tokens: string[], goldArcs: Arc[]) {
    loading.value = true
    error.value = null
    try {
      const res = await api.post('/dep/parse', { tokens, gold_arcs: goldArcs })
      result.value = res.data
      currentStep.value = 0
    } catch (e: any) {
      error.value = e.response?.data?.detail || '解析失败'
    } finally {
      loading.value = false
    }
  }

  async function validateTransition(tokens: string[], goldArcs: Arc[], currentState: any, action: string, relation: string) {
    try {
      const res = await api.post('/dep/validate-transition', {
        tokens,
        gold_arcs: goldArcs,
        current_state: currentState,
        action,
        relation
      })
      lastValidation.value = res.data
      return res.data
    } catch (e: any) {
      error.value = e.response?.data?.detail || '验证失败'
      return null
    }
  }

  async function applyStep(currentState: any, action: string, relation: string) {
    try {
      const res = await api.post('/dep/step', {
        current_state: currentState,
        action,
        relation
      })
      if (res.data.is_valid) {
        manualState.value = res.data.new_state
      }
      return res.data
    } catch (e: any) {
      error.value = e.response?.data?.detail || '执行失败'
      return null
    }
  }

  function initManualState(numTokens: number) {
    manualState.value = {
      step: 0,
      stack: [0],
      buffer: Array.from({ length: numTokens }, (_, i) => i + 1),
      arcs: []
    }
  }

  function stepForward() {
    if (result.value && currentStep.value < result.value.steps.length - 1) {
      currentStep.value++
    }
  }

  function stepBackward() {
    if (currentStep.value > 0) {
      currentStep.value--
    }
  }

  function play() {
    if (!result.value) return
    isPlaying.value = true
    playTimer = window.setInterval(() => {
      if (result.value && currentStep.value < result.value.steps.length - 1) {
        currentStep.value++
      } else {
        pause()
      }
    }, playbackSpeed.value)
  }

  function pause() {
    isPlaying.value = false
    if (playTimer !== null) {
      clearInterval(playTimer)
      playTimer = null
    }
  }

  function reset() {
    currentStep.value = 0
    pause()
  }

  return {
    result, currentStep, isPlaying, playbackSpeed, loading, error,
    mode, manualState, lastValidation,
    parseWithOracle, validateTransition, applyStep, initManualState,
    stepForward, stepBackward, play, pause, reset
  }
})
