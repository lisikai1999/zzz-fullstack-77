export interface Production {
  id?: number
  lhs: string
  rhs: string[]
  is_terminal: boolean
}

export interface GrammarData {
  id: number
  name: string
  description: string
  start_symbol: string
  rules: Production[]
}

export interface CYKStep {
  row: number
  col: number
  symbol: string
  rule: string
  split: number | null
}

export interface CYKResult {
  success: boolean
  matrix: string[][][]
  steps: CYKStep[]
  parse_trees: TreeNode[]
  failure_position: number | null
  tokens: string[]
}

export interface TreeNode {
  label: string
  rule?: string
  children?: TreeNode[]
}

export interface Arc {
  head: number
  dep: number
  relation: string
}

export interface TransitionState {
  step: number
  action: string
  relation: string | null
  stack: number[]
  buffer: number[]
  arcs: Arc[]
  is_valid: boolean
  violation: string | null
}

export interface DepParseResult {
  sentence: string[]
  steps: TransitionState[]
  final_arcs: Arc[]
  is_projective: boolean
  crossing_arcs: { arc1: Arc; arc2: Arc }[]
}

export interface ValidateResult {
  is_valid: boolean
  violation: string | null
  is_oracle_recommended: boolean
  oracle_action: string
  oracle_relation: string
}
