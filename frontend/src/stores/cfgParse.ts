import { defineStore } from 'pinia'
import { ref } from 'vue'
import api from '../api/client'
import type { CYKResult } from '../types'

export const useCfgParseStore = defineStore('cfgParse', () => {
  const result = ref<CYKResult | null>(null)
  const currentStep = ref(0)
  const isPlaying = ref(false)
  const playbackSpeed = ref(500)
  const loading = ref(false)
  const error = ref<string | null>(null)

  let playTimer: number | null = null

  async function parse(grammarId: number, sentence: string, tokens?: string[]) {
    loading.value = true
    error.value = null
    try {
      const res = await api.post('/cfg/parse', {
        grammar_id: grammarId,
        sentence,
        tokens: tokens || null
      })
      result.value = res.data
      currentStep.value = 0
    } catch (e: any) {
      error.value = e.response?.data?.detail || '解析失败'
    } finally {
      loading.value = false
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

  return { result, currentStep, isPlaying, playbackSpeed, loading, error, parse, stepForward, stepBackward, play, pause, reset }
})
