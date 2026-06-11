import * as d3 from 'd3'
import type { TreeNode } from '../types'

export function renderParseTree(container: HTMLElement, treeData: TreeNode): void {
  if (!treeData) return

  const margin = { top: 30, right: 30, bottom: 30, left: 30 }
  const nodeRadius = 18

  const root = d3.hierarchy(treeData, d => d.children)
  const treeLayout = d3.tree<TreeNode>().nodeSize([60, 80])
  treeLayout(root)

  const nodes = root.descendants()
  const links = root.links()

  // Calculate bounding box
  let minX = Infinity, maxX = -Infinity, minY = Infinity, maxY = -Infinity
  nodes.forEach(n => {
    const nx = n.x ?? 0
    const ny = n.y ?? 0
    if (nx < minX) minX = nx
    if (nx > maxX) maxX = nx
    if (ny < minY) minY = ny
    if (ny > maxY) maxY = ny
  })

  const width = (maxX - minX) + margin.left + margin.right + 60
  const height = (maxY - minY) + margin.top + margin.bottom + 60

  const svg = d3.select(container)
    .append('svg')
    .attr('width', width)
    .attr('height', height)

  const g = svg.append('g')
    .attr('transform', `translate(${-minX + margin.left + 30}, ${margin.top})`)

  // Draw links
  g.selectAll('.link')
    .data(links)
    .join('path')
    .attr('class', 'link')
    .attr('d', d => {
      const sx = d.source.x ?? 0, sy = d.source.y ?? 0
      const tx = d.target.x ?? 0, ty = d.target.y ?? 0
      return `M${sx},${sy} C${sx},${(sy + ty) / 2} ${tx},${(sy + ty) / 2} ${tx},${ty}`
    })
    .attr('fill', 'none')
    .attr('stroke', '#90a4ae')
    .attr('stroke-width', 1.5)

  // Draw nodes
  const nodeGroups = g.selectAll('.node')
    .data(nodes)
    .join('g')
    .attr('class', 'node')
    .attr('transform', d => `translate(${d.x},${d.y})`)

  // Determine if node is terminal (leaf with no further children in the original tree sense)
  nodeGroups.each(function(d) {
    const el = d3.select(this)
    const isLeaf = !d.data.children || d.data.children.length === 0 ||
      (d.data.children.length === 1 && !d.data.children[0].children)
    const isTerminalWord = !d.children || d.children.length === 0

    if (isTerminalWord) {
      el.append('rect')
        .attr('x', -25)
        .attr('y', -12)
        .attr('width', 50)
        .attr('height', 24)
        .attr('fill', '#e8f5e9')
        .attr('stroke', '#66bb6a')
        .attr('stroke-width', 1.5)
        .attr('rx', 4)
    } else {
      el.append('circle')
        .attr('r', nodeRadius)
        .attr('fill', isLeaf ? '#fff3e0' : '#e3f2fd')
        .attr('stroke', isLeaf ? '#ff9800' : '#1565c0')
        .attr('stroke-width', 1.5)
    }

    el.append('text')
      .attr('text-anchor', 'middle')
      .attr('dominant-baseline', 'middle')
      .attr('font-size', isTerminalWord ? '11px' : '12px')
      .attr('font-weight', isTerminalWord ? 'bold' : 'normal')
      .attr('font-family', 'monospace')
      .attr('fill', '#333')
      .text(d.data.label)
  })
}
