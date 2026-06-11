<template>
  <div class="dep-page">
    <div class="card">
      <h2>依存分析器（Arc-Standard）</h2>
      <div class="mode-tabs">
        <button class="btn" :class="store.mode === 'oracle' ? 'btn-primary' : 'btn-secondary'"
          @click="store.mode = 'oracle'">Oracle 演示</button>
        <button class="btn" :class="store.mode === 'manual' ? 'btn-primary' : 'btn-secondary'"
          @click="store.mode = 'manual'">手动练习</button>
      </div>

      <div class="input-section">
        <div class="token-input">
          <label>句子词序列（空格分隔）：</label>
          <input v-model="tokensText" placeholder="例: the cat sat on the mat" @keyup.enter="initParse" />
        </div>
        <div class="arcs-input">
          <label>Gold 依存弧（每行: head dep relation）：</label>
          <textarea v-model="arcsText" rows="4" placeholder="3 2 nsubj&#10;2 1 det&#10;0 3 root"></textarea>
        </div>
        <button class="btn btn-primary" @click="initParse" :disabled="!tokensText.trim()">
          {{ store.mode === 'oracle' ? '运行 Oracle' : '开始练习' }}
        </button>
      </div>
      <div v-if="store.error" class="error">{{ store.error }}</div>
    </div>

    <!-- Oracle Mode -->
    <template v-if="store.mode === 'oracle' && store.result">
      <div class="card">
        <div class="result-header">
          <h3>转移序列</h3>
          <div class="playback-controls">
            <button class="btn btn-secondary" @click="store.reset()">⏮</button>
            <button class="btn btn-secondary" @click="store.stepBackward()">◀</button>
            <button class="btn btn-primary" v-if="!store.isPlaying" @click="store.play()">▶ 播放</button>
            <button class="btn btn-danger" v-else @click="store.pause()">⏸ 暂停</button>
            <button class="btn btn-secondary" @click="store.stepForward()">▶</button>
            <span class="step-info">步骤 {{ store.currentStep }} / {{ store.result.steps.length - 1 }}</span>
          </div>
        </div>

        <div class="state-display" v-if="currentState">
          <div class="action-badge" :class="'action-' + currentState.action.toLowerCase()">
            {{ currentState.action }}
            <span v-if="currentState.relation">（{{ currentState.relation }}）</span>
          </div>
          <div class="stack-buffer">
            <div class="stack-view">
              <h4>栈 (Stack)</h4>
              <div class="token-list stack">
                <span v-for="idx in currentState.stack" :key="'s'+idx" class="token-item">
                  {{ idx === 0 ? 'ROOT' : tokens[idx - 1] }}
                </span>
              </div>
            </div>
            <div class="buffer-view">
              <h4>缓冲区 (Buffer)</h4>
              <div class="token-list buffer">
                <span v-for="idx in currentState.buffer" :key="'b'+idx" class="token-item">
                  {{ tokens[idx - 1] }}
                </span>
              </div>
            </div>
          </div>
          <div class="arcs-view">
            <h4>已建立的弧</h4>
            <div class="arc-list">
              <span v-for="(arc, i) in currentState.arcs" :key="i" class="arc-item">
                {{ arcLabel(arc) }}
              </span>
              <span v-if="!currentState.arcs.length" class="empty">（暂无）</span>
            </div>
          </div>
        </div>
      </div>

      <div class="card">
        <h3>
          依存树
          <span v-if="!store.result.is_projective" class="nonproj-warning">⚠ 非投射</span>
        </h3>
        <div ref="depTreeContainer" class="dep-tree-container"></div>
      </div>
    </template>

    <!-- Manual Mode -->
    <template v-if="store.mode === 'manual' && store.manualState">
      <div class="card">
        <h3>手动操作</h3>
        <div class="state-display">
          <div class="stack-buffer">
            <div class="stack-view">
              <h4>栈 (Stack)</h4>
              <div class="token-list stack">
                <span v-for="idx in store.manualState.stack" :key="'s'+idx" class="token-item">
                  {{ idx === 0 ? 'ROOT' : tokens[idx - 1] }}
                </span>
              </div>
            </div>
            <div class="buffer-view">
              <h4>缓冲区 (Buffer)</h4>
              <div class="token-list buffer">
                <span v-for="idx in store.manualState.buffer" :key="'b'+idx" class="token-item">
                  {{ tokens[idx - 1] }}
                </span>
              </div>
            </div>
          </div>
          <div class="arcs-view">
            <h4>已建立的弧</h4>
            <div class="arc-list">
              <span v-for="(arc, i) in store.manualState.arcs" :key="i" class="arc-item">
                {{ arcLabel(arc) }}
              </span>
              <span v-if="!store.manualState.arcs.length" class="empty">（暂无）</span>
            </div>
          </div>
        </div>

        <div class="manual-controls">
          <div class="action-buttons">
            <label class="relation-input">
              关系标签：
              <input v-model="manualRelation" placeholder="dep" style="width:100px" />
            </label>
            <button class="btn btn-primary" @click="manualAction('SHIFT')">Shift</button>
            <button class="btn btn-success" @click="manualAction('LEFT_ARC')">Left-Arc</button>
            <button class="btn btn-success" @click="manualAction('RIGHT_ARC')">Right-Arc</button>
            <button class="btn btn-secondary" @click="manualAction('REDUCE')">Reduce</button>
          </div>
          <div v-if="store.lastValidation" class="validation-feedback" :class="feedbackClass">
            <template v-if="!store.lastValidation.is_valid">
              ✗ 非法操作：{{ store.lastValidation.violation }}
            </template>
            <template v-else-if="store.lastValidation.is_oracle_recommended">
              ✓ 正确！与 Oracle 推荐一致
            </template>
            <template v-else>
              △ 合法但非最优。Oracle 推荐：{{ store.lastValidation.oracle_action }}
              <span v-if="store.lastValidation.oracle_relation">（{{ store.lastValidation.oracle_relation }}）</span>
            </template>
          </div>
          <div v-if="isManualTerminal" class="terminal-notice">
            🎉 解析完成！
          </div>
        </div>
      </div>

      <div class="card" v-if="store.manualState.arcs.length > 0">
        <h3>当前依存树</h3>
        <div ref="manualTreeContainer" class="dep-tree-container"></div>
      </div>
    </template>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, watch, nextTick } from 'vue'
import { useDepParseStore } from '../../stores/depParse'
import { renderDepTree } from '../../visualizations/d3-dep-tree'
import type { Arc } from '../../types'

const store = useDepParseStore()

const tokensText = ref('the cat sat on the mat')
const arcsText = ref('2 1 det\n3 2 nsubj\n0 3 root\n3 4 prep\n6 5 det\n4 6 pobj')
const manualRelation = ref('dep')
const depTreeContainer = ref<HTMLElement | null>(null)
const manualTreeContainer = ref<HTMLElement | null>(null)

const tokens = computed(() => tokensText.value.trim().split(/\s+/))

const goldArcs = computed<Arc[]>(() => {
  return arcsText.value.trim().split('\n')
    .filter(l => l.trim())
    .map(line => {
      const [head, dep, rel] = line.trim().split(/\s+/)
      return { head: parseInt(head), dep: parseInt(dep), relation: rel || 'dep' }
    })
})

const currentState = computed(() => {
  if (!store.result) return null
  return store.result.steps[store.currentStep]
})

const isManualTerminal = computed(() => {
  if (!store.manualState) return false
  return store.manualState.buffer.length === 0 && store.manualState.stack.length === 1
})

const feedbackClass = computed(() => {
  if (!store.lastValidation) return ''
  if (!store.lastValidation.is_valid) return 'feedback-invalid'
  if (store.lastValidation.is_oracle_recommended) return 'feedback-correct'
  return 'feedback-suboptimal'
})

function arcLabel(arc: Arc | any): string {
  const headLabel = arc.head === 0 ? 'ROOT' : tokens.value[arc.head - 1]
  const depLabel = tokens.value[arc.dep - 1]
  return `${headLabel} →(${arc.relation})→ ${depLabel}`
}

async function initParse() {
  if (store.mode === 'oracle') {
    await store.parseWithOracle(tokens.value, goldArcs.value)
    await nextTick()
    drawDepTree()
  } else {
    store.initManualState(tokens.value.length)
    store.lastValidation = null
  }
}

async function manualAction(action: string) {
  if (!store.manualState || isManualTerminal.value) return
  const validation = await store.validateTransition(
    tokens.value, goldArcs.value, store.manualState, action, manualRelation.value
  )
  if (validation && validation.is_valid) {
    await store.applyStep(store.manualState, action, manualRelation.value)
    await nextTick()
    drawManualTree()
  }
}

function drawDepTree() {
  if (!depTreeContainer.value || !store.result) return
  depTreeContainer.value.innerHTML = ''
  renderDepTree(depTreeContainer.value, {
    tokens: store.result.sentence,
    arcs: store.result.final_arcs,
    crossingArcs: store.result.crossing_arcs
  })
}

function drawManualTree() {
  if (!manualTreeContainer.value || !store.manualState) return
  manualTreeContainer.value.innerHTML = ''
  if (store.manualState.arcs.length > 0) {
    renderDepTree(manualTreeContainer.value, {
      tokens: tokens.value,
      arcs: store.manualState.arcs,
      crossingArcs: []
    })
  }
}

watch(() => store.currentStep, async () => {
  await nextTick()
  drawDepTree()
})
</script>

<style scoped>
.mode-tabs {
  display: flex;
  gap: 0.5rem;
  margin: 1rem 0;
}

.input-section {
  display: flex;
  flex-direction: column;
  gap: 0.8rem;
}

.token-input, .arcs-input {
  display: flex;
  flex-direction: column;
  gap: 0.3rem;
}

.token-input label, .arcs-input label {
  font-size: 0.9rem;
  color: #555;
}

.token-input input {
  max-width: 400px;
}

.arcs-input textarea {
  max-width: 400px;
  font-family: monospace;
  padding: 0.5rem;
  border: 1px solid #ddd;
  border-radius: 4px;
}

.error {
  color: #c62828;
  margin-top: 0.5rem;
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

.state-display {
  margin-top: 1rem;
}

.action-badge {
  display: inline-block;
  padding: 0.3rem 0.8rem;
  border-radius: 4px;
  font-weight: bold;
  margin-bottom: 1rem;
}

.action-init { background: #e0e0e0; }
.action-shift { background: #bbdefb; color: #1565c0; }
.action-left_arc { background: #c8e6c9; color: #2e7d32; }
.action-right_arc { background: #ffe0b2; color: #e65100; }
.action-reduce { background: #f3e5f5; color: #6a1b9a; }

.stack-buffer {
  display: flex;
  gap: 2rem;
  margin-bottom: 1rem;
}

.stack-view, .buffer-view {
  flex: 1;
}

.stack-view h4, .buffer-view h4 {
  margin-bottom: 0.5rem;
  font-size: 0.9rem;
  color: #555;
}

.token-list {
  display: flex;
  gap: 0.3rem;
  flex-wrap: wrap;
  min-height: 2rem;
  padding: 0.5rem;
  border-radius: 4px;
}

.token-list.stack { background: #e3f2fd; }
.token-list.buffer { background: #f3e5f5; }

.token-item {
  padding: 0.3rem 0.6rem;
  background: white;
  border-radius: 3px;
  font-family: monospace;
  font-size: 0.9rem;
  box-shadow: 0 1px 2px rgba(0,0,0,0.1);
}

.arcs-view h4 {
  margin-bottom: 0.5rem;
  font-size: 0.9rem;
  color: #555;
}

.arc-list {
  display: flex;
  flex-wrap: wrap;
  gap: 0.5rem;
}

.arc-item {
  padding: 0.2rem 0.6rem;
  background: #e8f5e9;
  border-radius: 3px;
  font-family: monospace;
  font-size: 0.85rem;
}

.empty { color: #999; font-style: italic; }

.manual-controls {
  margin-top: 1.5rem;
  padding-top: 1rem;
  border-top: 1px solid #eee;
}

.action-buttons {
  display: flex;
  gap: 0.5rem;
  align-items: center;
}

.relation-input {
  font-size: 0.85rem;
  display: flex;
  align-items: center;
  gap: 0.3rem;
}

.validation-feedback {
  margin-top: 0.8rem;
  padding: 0.6rem 1rem;
  border-radius: 4px;
  font-size: 0.9rem;
}

.feedback-invalid { background: #ffebee; color: #c62828; }
.feedback-correct { background: #e8f5e9; color: #2e7d32; }
.feedback-suboptimal { background: #fff8e1; color: #f57f17; }

.terminal-notice {
  margin-top: 0.8rem;
  padding: 0.6rem;
  background: #e8f5e9;
  border-radius: 4px;
  font-size: 1.1rem;
  text-align: center;
}

.nonproj-warning {
  color: #f57c00;
  font-size: 0.9rem;
}

.dep-tree-container {
  overflow-x: auto;
  min-height: 200px;
}
</style>
