import * as d3 from 'd3'
import type { Arc } from '../types'

interface DepTreeOptions {
  tokens: string[]
  arcs: Arc[]
  crossingArcs: { arc1: Arc; arc2: Arc }[]
}

export function renderDepTree(container: HTMLElement, options: DepTreeOptions): void {
  const { tokens, arcs, crossingArcs } = options
  const n = tokens.length
  if (n === 0) return

  const tokenSpacing = 90
  const margin = { top: 20, right: 40, bottom: 50, left: 40 }
  const arcAreaHeight = Math.min(n * 25, 200)
  const width = n * tokenSpacing + margin.left + margin.right
  const height = arcAreaHeight + margin.top + margin.bottom + 40

  // Build set of crossing arc keys for highlighting
  const crossingKeys = new Set<string>()
  for (const { arc1, arc2 } of crossingArcs) {
    crossingKeys.add(arcKey(arc1))
    crossingKeys.add(arcKey(arc2))
  }

  const svg = d3.select(container)
    .append('svg')
    .attr('width', width)
    .attr('height', height)

  const g = svg.append('g')
    .attr('transform', `translate(${margin.left}, ${margin.top})`)

  const tokenY = arcAreaHeight + 20

  // Draw tokens
  tokens.forEach((token, i) => {
    const x = i * tokenSpacing + tokenSpacing / 2

    g.append('text')
      .attr('x', x)
      .attr('y', tokenY + 15)
      .attr('text-anchor', 'middle')
      .attr('font-size', '13px')
      .attr('font-weight', 'bold')
      .attr('fill', '#333')
      .text(token)

    g.append('text')
      .attr('x', x)
      .attr('y', tokenY + 30)
      .attr('text-anchor', 'middle')
      .attr('font-size', '10px')
      .attr('fill', '#999')
      .text(`${i + 1}`)
  })

  // Draw ROOT marker
  g.append('text')
    .attr('x', -20)
    .attr('y', tokenY + 15)
    .attr('text-anchor', 'middle')
    .attr('font-size', '10px')
    .attr('fill', '#666')
    .text('ROOT')

  // Draw arcs
  arcs.forEach(arc => {
    const headX = arc.head === 0 ? -20 : (arc.head - 1) * tokenSpacing + tokenSpacing / 2
    const depX = (arc.dep - 1) * tokenSpacing + tokenSpacing / 2
    const distance = Math.abs(arc.head === 0 ? arc.dep : arc.head - arc.dep)
    const arcHeight = Math.min(distance * 25, arcAreaHeight - 10)
    const midX = (headX + depX) / 2
    const isCrossing = crossingKeys.has(arcKey(arc))
    const color = isCrossing ? '#c62828' : '#1565c0'

    // Draw bezier arc above tokens
    const path = g.append('path')
      .attr('d', `M${headX},${tokenY} Q${midX},${tokenY - arcHeight} ${depX},${tokenY}`)
      .attr('fill', 'none')
      .attr('stroke', color)
      .attr('stroke-width', isCrossing ? 2 : 1.5)

    if (isCrossing) {
      path.attr('stroke-dasharray', '4,2')
    }

    // Arrow at dependent end
    const arrowSize = 5
    const angle = depX > headX ? Math.PI / 6 : -Math.PI / 6
    g.append('polygon')
      .attr('points', `0,-${arrowSize} ${arrowSize},${arrowSize} -${arrowSize},${arrowSize}`)
      .attr('transform', `translate(${depX},${tokenY - 2}) rotate(180)`)
      .attr('fill', color)

    // Relation label at midpoint
    g.append('text')
      .attr('x', midX)
      .attr('y', tokenY - arcHeight / 2 - 8)
      .attr('text-anchor', 'middle')
      .attr('font-size', '9px')
      .attr('fill', color)
      .text(arc.relation)
  })
}

function arcKey(arc: Arc): string {
  return `${arc.head}-${arc.dep}-${arc.relation}`
}
