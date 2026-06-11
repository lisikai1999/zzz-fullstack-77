import * as d3 from 'd3'
import type { CYKStep } from '../types'

interface CYKMatrixOptions {
  tokens: string[]
  matrix: string[][][]
  steps: CYKStep[]
  currentStep: number
  failurePosition: number | null
}

export function renderCYKMatrix(container: HTMLElement, options: CYKMatrixOptions): void {
  const { tokens, matrix, steps, currentStep, failurePosition } = options
  const n = tokens.length
  if (n === 0) return

  const cellSize = 70
  const padding = 40
  const width = n * cellSize + padding * 2
  const height = n * cellSize + padding * 2 + 30

  const svg = d3.select(container)
    .append('svg')
    .attr('width', width)
    .attr('height', height)

  const g = svg.append('g')
    .attr('transform', `translate(${padding}, ${padding})`)

  // Determine which cells are filled up to currentStep
  const filledCells = new Set<string>()
  const currentCellKey = currentStep >= 0 && currentStep < steps.length
    ? `${steps[currentStep].row}-${steps[currentStep].col}`
    : null

  for (let i = 0; i <= currentStep && i < steps.length; i++) {
    filledCells.add(`${steps[i].row}-${steps[i].col}`)
  }

  // Draw cells (upper-triangle: row = span_length - 1, col = start)
  for (let row = 0; row < n; row++) {
    for (let col = 0; col < n - row; col++) {
      const cellKey = `${row}-${col}`
      const x = col * cellSize
      const y = (n - 1 - row) * cellSize

      const cellGroup = g.append('g')
        .attr('transform', `translate(${x}, ${y})`)

      let fillColor = '#fafafa'
      let strokeColor = '#ccc'
      let strokeWidth = 1

      if (filledCells.has(cellKey) && matrix[row][col].length > 0) {
        fillColor = '#e3f2fd'
        strokeColor = '#90caf9'
      }
      if (cellKey === currentCellKey) {
        fillColor = '#bbdefb'
        strokeColor = '#1565c0'
        strokeWidth = 2
      }

      cellGroup.append('rect')
        .attr('width', cellSize - 2)
        .attr('height', cellSize - 2)
        .attr('x', 1)
        .attr('y', 1)
        .attr('fill', fillColor)
        .attr('stroke', strokeColor)
        .attr('stroke-width', strokeWidth)
        .attr('rx', 3)

      // Show nonterminals in cell if filled
      if (filledCells.has(cellKey)) {
        const symbols = matrix[row][col]
        const text = symbols.join(', ')
        cellGroup.append('text')
          .attr('x', cellSize / 2)
          .attr('y', cellSize / 2)
          .attr('text-anchor', 'middle')
          .attr('dominant-baseline', 'middle')
          .attr('font-size', symbols.length > 2 ? '9px' : '11px')
          .attr('font-family', 'monospace')
          .attr('fill', '#1a237e')
          .text(text.length > 10 ? text.slice(0, 9) + '…' : text)
      }
    }
  }

  // Draw token labels at bottom
  const tokenRow = g.append('g')
    .attr('transform', `translate(0, ${n * cellSize + 5})`)

  tokens.forEach((token, i) => {
    const isFailure = failurePosition !== null && i === failurePosition
    tokenRow.append('text')
      .attr('x', i * cellSize + cellSize / 2)
      .attr('y', 15)
      .attr('text-anchor', 'middle')
      .attr('font-size', '12px')
      .attr('font-weight', 'bold')
      .attr('fill', isFailure ? '#c62828' : '#333')
      .text(token)
  })

  // Row labels (span length)
  for (let row = 0; row < n; row++) {
    g.append('text')
      .attr('x', -25)
      .attr('y', (n - 1 - row) * cellSize + cellSize / 2)
      .attr('text-anchor', 'middle')
      .attr('dominant-baseline', 'middle')
      .attr('font-size', '10px')
      .attr('fill', '#666')
      .text(`${row + 1}`)
  }
}
