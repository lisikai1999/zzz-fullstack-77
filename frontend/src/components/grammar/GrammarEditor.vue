<template>
  <div class="grammar-editor">
    <div class="card">
      <div class="editor-header">
        <h2>语法规则编辑器</h2>
        <div class="grammar-actions">
          <select v-model="selectedGrammarId" @change="loadGrammar">
            <option :value="null">-- 选择已有语法 --</option>
            <option v-for="g in grammarStore.grammars" :key="g.id" :value="g.id">{{ g.name }}</option>
          </select>
          <button class="btn btn-primary" @click="saveGrammar">保存语法</button>
          <button class="btn btn-danger" v-if="selectedGrammarId" @click="deleteGrammar">删除</button>
        </div>
      </div>

      <div class="grammar-meta">
        <label>
          语法名称：
          <input v-model="grammarName" placeholder="例: 简单英语语法" />
        </label>
        <label>
          起始符号：
          <input v-model="startSymbol" placeholder="S" style="width: 80px" />
        </label>
        <label>
          描述：
          <input v-model="grammarDesc" placeholder="可选描述" style="width: 300px" />
        </label>
      </div>

      <div class="rules-section">
        <h3>产生式规则</h3>
        <p class="hint">格式：非终结符 → 符号序列（空格分隔），终结符使用小写字母</p>

        <div v-for="(rule, idx) in rules" :key="idx" class="rule-row">
          <input v-model="rule.lhs" placeholder="LHS" class="rule-lhs" />
          <span class="arrow">→</span>
          <input v-model="rule.rhsText" placeholder="rhs1 rhs2 ..." class="rule-rhs" />
          <label class="terminal-check">
            <input type="checkbox" v-model="rule.isTerminal" />
            终结符
          </label>
          <button class="btn btn-danger btn-sm" @click="removeRule(idx)">×</button>
        </div>

        <button class="btn btn-secondary" @click="addRule">+ 添加规则</button>
      </div>

      <div class="cnf-section" v-if="cnfResult">
        <h3>CNF 转换结果</h3>
        <div class="cnf-rules">
          <div v-for="(r, i) in cnfResult.rules" :key="i" class="cnf-rule" :class="{ synthetic: r.is_synthetic }">
            {{ r.lhs }} → {{ r.rhs.join(' ') }}
            <span v-if="r.is_synthetic" class="tag">合成</span>
          </div>
        </div>
      </div>

      <button class="btn btn-success" @click="showCNF" :disabled="rules.length === 0" style="margin-top: 1rem;">
        预览 CNF 转换
      </button>
    </div>

    <div class="card" v-if="presetGrammars.length">
      <h3>预设语法示例</h3>
      <div class="presets">
        <button v-for="p in presetGrammars" :key="p.name" class="btn btn-secondary" @click="loadPreset(p)">
          {{ p.name }}
        </button>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useGrammarStore } from '../../stores/grammar'

const grammarStore = useGrammarStore()

const selectedGrammarId = ref<number | null>(null)
const grammarName = ref('简单英语语法')
const grammarDesc = ref('')
const startSymbol = ref('S')
const cnfResult = ref<any>(null)

interface RuleRow {
  lhs: string
  rhsText: string
  isTerminal: boolean
}

const rules = ref<RuleRow[]>([
  { lhs: 'S', rhsText: 'NP VP', isTerminal: false },
  { lhs: 'NP', rhsText: 'Det N', isTerminal: false },
  { lhs: 'VP', rhsText: 'V NP', isTerminal: false },
  { lhs: 'Det', rhsText: 'the', isTerminal: true },
  { lhs: 'N', rhsText: 'dog', isTerminal: true },
  { lhs: 'N', rhsText: 'cat', isTerminal: true },
  { lhs: 'V', rhsText: 'saw', isTerminal: true },
])

const presetGrammars = ref([
  {
    name: '简单 NP-VP',
    start_symbol: 'S',
    rules: [
      { lhs: 'S', rhsText: 'NP VP', isTerminal: false },
      { lhs: 'NP', rhsText: 'Det N', isTerminal: false },
      { lhs: 'VP', rhsText: 'V NP', isTerminal: false },
      { lhs: 'VP', rhsText: 'V', isTerminal: false },
      { lhs: 'Det', rhsText: 'the', isTerminal: true },
      { lhs: 'Det', rhsText: 'a', isTerminal: true },
      { lhs: 'N', rhsText: 'dog', isTerminal: true },
      { lhs: 'N', rhsText: 'cat', isTerminal: true },
      { lhs: 'V', rhsText: 'saw', isTerminal: true },
      { lhs: 'V', rhsText: 'chased', isTerminal: true },
    ]
  },
  {
    name: '歧义 PP 附着',
    start_symbol: 'S',
    rules: [
      { lhs: 'S', rhsText: 'NP VP', isTerminal: false },
      { lhs: 'NP', rhsText: 'Det N', isTerminal: false },
      { lhs: 'NP', rhsText: 'NP PP', isTerminal: false },
      { lhs: 'VP', rhsText: 'V NP', isTerminal: false },
      { lhs: 'VP', rhsText: 'VP PP', isTerminal: false },
      { lhs: 'PP', rhsText: 'P NP', isTerminal: false },
      { lhs: 'Det', rhsText: 'the', isTerminal: true },
      { lhs: 'N', rhsText: 'man', isTerminal: true },
      { lhs: 'N', rhsText: 'dog', isTerminal: true },
      { lhs: 'N', rhsText: 'park', isTerminal: true },
      { lhs: 'V', rhsText: 'saw', isTerminal: true },
      { lhs: 'P', rhsText: 'in', isTerminal: true },
    ]
  }
])

function addRule() {
  rules.value.push({ lhs: '', rhsText: '', isTerminal: false })
}

function removeRule(idx: number) {
  rules.value.splice(idx, 1)
}

function rulesToPayload() {
  return rules.value
    .filter(r => r.lhs && r.rhsText)
    .map(r => ({
      lhs: r.lhs.trim(),
      rhs: r.rhsText.trim().split(/\s+/),
      is_terminal: r.isTerminal
    }))
}

async function saveGrammar() {
  const payload = {
    name: grammarName.value,
    description: grammarDesc.value,
    start_symbol: startSymbol.value,
    rules: rulesToPayload()
  }
  if (selectedGrammarId.value) {
    await grammarStore.updateGrammar(selectedGrammarId.value, payload)
  } else {
    const res = await grammarStore.createGrammar(payload)
    selectedGrammarId.value = res.id
  }
  cnfResult.value = null
}

async function deleteGrammar() {
  if (selectedGrammarId.value) {
    await grammarStore.deleteGrammar(selectedGrammarId.value)
    selectedGrammarId.value = null
    grammarName.value = ''
    grammarDesc.value = ''
    rules.value = []
  }
}

async function loadGrammar() {
  if (!selectedGrammarId.value) return
  await grammarStore.fetchGrammar(selectedGrammarId.value)
  const g = grammarStore.currentGrammar
  if (g) {
    grammarName.value = g.name
    grammarDesc.value = g.description
    startSymbol.value = g.start_symbol
    rules.value = g.rules.map(r => ({
      lhs: r.lhs,
      rhsText: r.rhs.join(' '),
      isTerminal: r.is_terminal
    }))
  }
  cnfResult.value = null
}

async function showCNF() {
  if (!selectedGrammarId.value) {
    await saveGrammar()
  }
  if (selectedGrammarId.value) {
    cnfResult.value = await grammarStore.generateCNF(selectedGrammarId.value)
  }
}

function loadPreset(preset: any) {
  grammarName.value = preset.name
  startSymbol.value = preset.start_symbol
  rules.value = [...preset.rules]
  selectedGrammarId.value = null
  cnfResult.value = null
}

onMounted(() => {
  grammarStore.fetchGrammars()
})
</script>

<style scoped>
.editor-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1rem;
}

.grammar-actions {
  display: flex;
  gap: 0.5rem;
  align-items: center;
}

.grammar-meta {
  display: flex;
  gap: 1.5rem;
  margin-bottom: 1.5rem;
  flex-wrap: wrap;
}

.grammar-meta label {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  font-size: 0.9rem;
}

.rules-section h3 {
  margin-bottom: 0.5rem;
}

.hint {
  font-size: 0.85rem;
  color: #666;
  margin-bottom: 1rem;
}

.rule-row {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  margin-bottom: 0.5rem;
}

.rule-lhs {
  width: 80px;
  text-align: center;
  font-weight: bold;
}

.rule-rhs {
  width: 250px;
}

.arrow {
  font-size: 1.1rem;
  color: #666;
}

.terminal-check {
  font-size: 0.85rem;
  display: flex;
  align-items: center;
  gap: 0.3rem;
}

.btn-sm {
  padding: 0.2rem 0.5rem;
  font-size: 0.85rem;
}

.cnf-section {
  margin-top: 1.5rem;
  padding-top: 1rem;
  border-top: 1px solid #eee;
}

.cnf-rules {
  display: flex;
  flex-wrap: wrap;
  gap: 0.5rem;
}

.cnf-rule {
  background: #e8eaf6;
  padding: 0.3rem 0.8rem;
  border-radius: 4px;
  font-family: monospace;
  font-size: 0.85rem;
}

.cnf-rule.synthetic {
  background: #fff3e0;
}

.tag {
  font-size: 0.7rem;
  background: #ff9800;
  color: white;
  padding: 0.1rem 0.3rem;
  border-radius: 2px;
  margin-left: 0.3rem;
}

.presets {
  display: flex;
  gap: 0.5rem;
  margin-top: 0.5rem;
}
</style>
