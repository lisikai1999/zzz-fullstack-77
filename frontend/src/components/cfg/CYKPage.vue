<template>
  <div class="cyk-page">
    <div class="card">
      <h2>CYK 解析器</h2>
      <div class="parse-controls">
        <select v-model="selectedGrammarId" @change="onGrammarChange">
          <option :value="null">-- 选择语法 --</option>
          <option v-for="g in grammarStore.grammars" :key="g.id" :value="g.id">{{ g.name }}</option>
        </select>
        <input v-model="sentence" placeholder="输入句子（空格分词）" class="sentence-input" @keyup.enter="runParse" />
        <button class="btn btn-primary" @click="runParse" :disabled="!selectedGrammarId || !sentence || store.loading">
          解析
        </button>
      </div>
      <div v-if="store.error" class="error">{{ store.error }}</div>
    </div>

    <div v-if="store.result" class="results">
      <div class="card">
        <div class="result-header">
          <h3>
            <span v-if="store.result.success" class="status-success">✓ 解析成功</span>
            <span v-else class="status-fail">✗ 解析失败</span>
          </h3>
          <div class="playback-controls">
            <button class="btn btn-secondary" @click="store.reset()">⏮</button>
            <button class="btn btn-secondary" @click="store.stepBackward()">◀</button>
            <button class="btn btn-primary" v-if="!store.isPlaying" @click="store.play()">▶ 播放</button>
            <button class="btn btn-danger" v-else @click="store.pause()">⏸ 暂停</button>
            <button class="btn btn-secondary" @click="store.stepForward()">▶</button>
            <span class="step-info">步骤 {{ store.currentStep + 1 }} / {{ store.result.steps.length }}</span>
            <label class="speed-control">
              速度:
              <input type="range" min="100" max="2000" step="100" v-model.number="store.playbackSpeed" />
              {{ store.playbackSpeed }}ms
            </label>
          </div>
        </div>

        <div v-if="store.result.failure_position !== null" class="failure-info">
          解析在位置 {{ store.result.failure_position }} 处失败：
          <span class="tokens-display">
            <span v-for="(t, i) in store.result.tokens" :key="i"
              :class="{ 'token': true, 'token-fail': i === store.result.failure_position }">
              {{ t }}
            </span>
          </span>
        </div>
      </div>

      <div class="card">
        <h3>CYK 三角矩阵</h3>
        <div ref="matrixContainer" class="matrix-container"></div>
      </div>

      <div class="card" v-if="store.result.success && store.result.parse_trees.length > 0">
        <h3>
          解析树
          <span v-if="store.result.parse_trees.length > 1" class="tree-count">
            ({{ store.result.parse_trees.length }} 棵 — 歧义)
          </span>
        </h3>
        <div class="tree-selector" v-if="store.result.parse_trees.length > 1">
          <button v-for="(_, i) in store.result.parse_trees" :key="i"
            class="btn" :class="selectedTree === i ? 'btn-primary' : 'btn-secondary'"
            @click="selectedTree = i">
            树 {{ i + 1 }}
          </button>
        </div>
        <div ref="treeContainer" class="tree-container"></div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, watch, onMounted, nextTick } from 'vue'
import { useGrammarStore } from '../../stores/grammar'
import { useCfgParseStore } from '../../stores/cfgParse'
import { renderCYKMatrix } from '../../visualizations/d3-cyk-matrix'
import { renderParseTree } from '../../visualizations/d3-parse-tree'

const grammarStore = useGrammarStore()
const store = useCfgParseStore()

const selectedGrammarId = ref<number | null>(null)
const sentence = ref('the dog saw the cat')
const selectedTree = ref(0)
const matrixContainer = ref<HTMLElement | null>(null)
const treeContainer = ref<HTMLElement | null>(null)

async function onGrammarChange() {
  if (selectedGrammarId.value) {
    await grammarStore.fetchGrammar(selectedGrammarId.value)
  }
}

async function runParse() {
  if (!selectedGrammarId.value || !sentence.value) return
  selectedTree.value = 0
  await store.parse(selectedGrammarId.value, sentence.value)
  await nextTick()
  drawMatrix()
  drawTree()
}

function drawMatrix() {
  if (!matrixContainer.value || !store.result) return
  matrixContainer.value.innerHTML = ''
  renderCYKMatrix(matrixContainer.value, {
    tokens: store.result.tokens,
    matrix: store.result.matrix,
    steps: store.result.steps,
    currentStep: store.currentStep,
    failurePosition: store.result.failure_position
  })
}

function drawTree() {
  if (!treeContainer.value || !store.result || !store.result.parse_trees.length) return
  treeContainer.value.innerHTML = ''
  renderParseTree(treeContainer.value, store.result.parse_trees[selectedTree.value])
}

watch(() => store.currentStep, () => { drawMatrix() })
watch(selectedTree, () => { drawTree() })

onMounted(() => {
  grammarStore.fetchGrammars()
})
</script>

<style scoped>
.parse-controls {
  display: flex;
  gap: 0.5rem;
  align-items: center;
  margin-top: 1rem;
}

.sentence-input {
  flex: 1;
  max-width: 400px;
}

.error {
  color: #c62828;
  margin-top: 0.5rem;
  font-size: 0.9rem;
}

.result-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-wrap: wrap;
  gap: 1rem;
}

.playback-controls {
  display: flex;
  gap: 0.3rem;
  align-items: center;
}

.step-info {
  font-size: 0.85rem;
  color: #666;
  margin-left: 0.5rem;
}

.speed-control {
  font-size: 0.85rem;
  display: flex;
  align-items: center;
  gap: 0.3rem;
  margin-left: 1rem;
}

.status-success {
  color: #2e7d32;
}

.status-fail {
  color: #c62828;
}

.failure-info {
  margin-top: 1rem;
  padding: 0.8rem;
  background: #ffebee;
  border-radius: 4px;
}

.tokens-display {
  display: inline-flex;
  gap: 0.3rem;
  margin-left: 0.5rem;
}

.token {
  padding: 0.2rem 0.5rem;
  background: #e8eaf6;
  border-radius: 3px;
  font-family: monospace;
}

.token-fail {
  background: #ef5350;
  color: white;
}

.matrix-container {
  overflow-x: auto;
  min-height: 200px;
}

.tree-container {
  overflow-x: auto;
  min-height: 300px;
}

.tree-selector {
  margin-bottom: 1rem;
  display: flex;
  gap: 0.3rem;
}

.tree-count {
  font-size: 0.85rem;
  color: #f57c00;
  font-weight: normal;
}
</style>
