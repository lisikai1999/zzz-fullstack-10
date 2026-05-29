<template>
  <div class="dp-container" ref="container"></div>
</template>

<script setup>
import { ref, onMounted, watch, nextTick } from 'vue'
import * as d3 from 'd3'

const props = defineProps({
  result: Object,
})

const container = ref(null)

function drawMatrix() {
  if (!container.value || !props.result) return

  const el = container.value
  el.innerHTML = ''

  const matrix = props.result.dp_matrix
  const path = props.result.traceback_path
  const seq1Labels = props.result.seq1_labels
  const seq2Labels = props.result.seq2_labels

  const rows = matrix.length
  const cols = matrix[0].length

  const cellSize = Math.min(40, Math.max(18, 600 / Math.max(rows, cols)))
  const margin = { top: 50, left: 50, right: 20, bottom: 20 }
  const width = cols * cellSize + margin.left + margin.right
  const height = rows * cellSize + margin.top + margin.bottom

  const svg = d3.select(el)
    .append('svg')
    .attr('width', width)
    .attr('height', height)

  const g = svg.append('g')
    .attr('transform', `translate(${margin.left}, ${margin.top})`)

  const allValues = matrix.flat()
  const minVal = d3.min(allValues)
  const maxVal = d3.max(allValues)

  const colorScale = d3.scaleSequential(d3.interpolateBlues)
    .domain([minVal, maxVal])

  // Draw cells
  for (let i = 0; i < rows; i++) {
    for (let j = 0; j < cols; j++) {
      g.append('rect')
        .attr('x', j * cellSize)
        .attr('y', i * cellSize)
        .attr('width', cellSize - 1)
        .attr('height', cellSize - 1)
        .attr('fill', colorScale(matrix[i][j]))
        .attr('rx', 2)

      if (cellSize >= 24) {
        g.append('text')
          .attr('x', j * cellSize + cellSize / 2)
          .attr('y', i * cellSize + cellSize / 2)
          .attr('text-anchor', 'middle')
          .attr('dominant-baseline', 'middle')
          .attr('font-size', Math.max(8, cellSize * 0.3))
          .attr('fill', matrix[i][j] > (maxVal + minVal) / 2 ? 'white' : '#333')
          .text(matrix[i][j])
      }
    }
  }

  // Draw traceback path
  if (path && path.length > 1) {
    const lineGenerator = d3.line()
      .x(d => d[1] * cellSize + cellSize / 2)
      .y(d => d[0] * cellSize + cellSize / 2)

    g.append('path')
      .datum(path)
      .attr('d', lineGenerator)
      .attr('fill', 'none')
      .attr('stroke', '#e74c3c')
      .attr('stroke-width', Math.max(2, cellSize * 0.08))
      .attr('stroke-linecap', 'round')
      .attr('stroke-linejoin', 'round')
      .attr('opacity', 0.85)

    path.forEach(([pi, pj]) => {
      g.append('circle')
        .attr('cx', pj * cellSize + cellSize / 2)
        .attr('cy', pi * cellSize + cellSize / 2)
        .attr('r', Math.max(3, cellSize * 0.12))
        .attr('fill', '#e74c3c')
    })
  }

  // Column labels (seq2)
  for (let j = 0; j < seq2Labels.length; j++) {
    svg.append('text')
      .attr('x', margin.left + (j + 1) * cellSize + cellSize / 2)
      .attr('y', margin.top - 10)
      .attr('text-anchor', 'middle')
      .attr('font-size', Math.max(10, cellSize * 0.35))
      .attr('font-weight', 'bold')
      .attr('fill', '#1a5276')
      .text(seq2Labels[j])
  }

  // Row labels (seq1)
  for (let i = 0; i < seq1Labels.length; i++) {
    svg.append('text')
      .attr('x', margin.left - 10)
      .attr('y', margin.top + (i + 1) * cellSize + cellSize / 2)
      .attr('text-anchor', 'middle')
      .attr('dominant-baseline', 'middle')
      .attr('font-size', Math.max(10, cellSize * 0.35))
      .attr('font-weight', 'bold')
      .attr('fill', '#1a5276')
      .text(seq1Labels[i])
  }
}

onMounted(() => drawMatrix())
watch(() => props.result, () => nextTick(drawMatrix))
</script>

<style scoped>
.dp-container {
  overflow-x: auto;
  padding: 1rem 0;
}
</style>
