<template>
  <div class="orf-map-container" ref="container"></div>
</template>

<script setup>
import { ref, onMounted, watch, nextTick } from 'vue'
import * as d3 from 'd3'

const props = defineProps({
  result: Object,
})

const container = ref(null)

function drawOrfMap() {
  if (!container.value || !props.result) return
  const el = container.value
  el.innerHTML = ''

  const { orfs, sequence_length } = props.result
  if (!orfs || orfs.length === 0) return

  const width = 900
  const trackHeight = 20
  const trackGap = 6
  const margin = { top: 40, right: 40, bottom: 40, left: 80 }

  // Group ORFs by strand and frame
  const tracks = [
    { label: '+1', orfs: orfs.filter(o => o.strand === '+' && o.frame === 1) },
    { label: '+2', orfs: orfs.filter(o => o.strand === '+' && o.frame === 2) },
    { label: '+3', orfs: orfs.filter(o => o.strand === '+' && o.frame === 3) },
    { label: '-1', orfs: orfs.filter(o => o.strand === '-' && o.frame === 1) },
    { label: '-2', orfs: orfs.filter(o => o.strand === '-' && o.frame === 2) },
    { label: '-3', orfs: orfs.filter(o => o.strand === '-' && o.frame === 3) },
  ]

  const height = tracks.length * (trackHeight + trackGap) + margin.top + margin.bottom

  const svg = d3.select(el)
    .append('svg')
    .attr('width', width)
    .attr('height', height)

  const g = svg.append('g')
    .attr('transform', `translate(${margin.left}, ${margin.top})`)

  const xScale = d3.scaleLinear()
    .domain([0, sequence_length])
    .range([0, width - margin.left - margin.right])

  // X axis
  g.append('g')
    .attr('transform', `translate(0, ${tracks.length * (trackHeight + trackGap)})`)
    .call(d3.axisBottom(xScale).ticks(10).tickFormat(d => `${d} bp`))
    .selectAll('text')
    .attr('font-size', '10px')

  // Color scale for ORF length
  const maxLen = d3.max(orfs, d => d.length_nt) || 1
  const colorScale = d3.scaleSequential(d3.interpolateViridis)
    .domain([0, maxLen])

  // Draw tracks
  tracks.forEach((track, ti) => {
    const y = ti * (trackHeight + trackGap)

    // Track label
    svg.append('text')
      .attr('x', margin.left - 10)
      .attr('y', margin.top + y + trackHeight / 2)
      .attr('text-anchor', 'end')
      .attr('dominant-baseline', 'middle')
      .attr('font-size', '11px')
      .attr('font-weight', 'bold')
      .attr('fill', track.label.startsWith('+') ? '#1e8449' : '#c0392b')
      .text(track.label)

    // Track background
    g.append('rect')
      .attr('x', 0)
      .attr('y', y)
      .attr('width', width - margin.left - margin.right)
      .attr('height', trackHeight)
      .attr('fill', '#f8f9fa')
      .attr('rx', 3)

    // ORF rectangles
    track.orfs.forEach(orf => {
      const x = xScale(Math.min(orf.start, orf.end))
      const w = Math.max(2, xScale(Math.abs(orf.end - orf.start)) - xScale(0))

      const orfG = g.append('g')
        .style('cursor', 'pointer')

      orfG.append('rect')
        .attr('x', x)
        .attr('y', y + 2)
        .attr('width', w)
        .attr('height', trackHeight - 4)
        .attr('fill', colorScale(orf.length_nt))
        .attr('rx', 3)
        .attr('opacity', 0.85)
        .on('mouseover', function() {
          d3.select(this).attr('opacity', 1).attr('stroke', '#333').attr('stroke-width', 1)
        })
        .on('mouseout', function() {
          d3.select(this).attr('opacity', 0.85).attr('stroke', 'none')
        })

      // Arrow direction
      if (w > 15) {
        const arrowX = track.label.startsWith('+') ? x + w - 6 : x + 3
        orfG.append('text')
          .attr('x', arrowX)
          .attr('y', y + trackHeight / 2 + 1)
          .attr('font-size', '10px')
          .attr('fill', 'white')
          .attr('dominant-baseline', 'middle')
          .text(track.label.startsWith('+') ? '▶' : '◀')
      }

      // Domain indicators
      if (orf.domains && orf.domains.length > 0) {
        orfG.append('circle')
          .attr('cx', x + w / 2)
          .attr('cy', y)
          .attr('r', 3)
          .attr('fill', '#e74c3c')
      }
    })
  })

  // Legend
  const legendG = svg.append('g')
    .attr('transform', `translate(${margin.left}, ${height - 15})`)

  legendG.append('text')
    .attr('x', 0)
    .attr('y', 0)
    .attr('font-size', '10px')
    .attr('fill', '#666')
    .text('ORF 长度: 短')

  const legendWidth = 100
  const legendScale = d3.scaleLinear().domain([0, maxLen]).range([0, legendWidth])

  for (let i = 0; i < legendWidth; i++) {
    legendG.append('rect')
      .attr('x', 50 + i)
      .attr('y', -8)
      .attr('width', 1)
      .attr('height', 10)
      .attr('fill', colorScale(legendScale.invert(i)))
  }

  legendG.append('text')
    .attr('x', 155)
    .attr('y', 0)
    .attr('font-size', '10px')
    .attr('fill', '#666')
    .text('长')

  legendG.append('circle')
    .attr('cx', 200)
    .attr('cy', -3)
    .attr('r', 3)
    .attr('fill', '#e74c3c')

  legendG.append('text')
    .attr('x', 208)
    .attr('y', 0)
    .attr('font-size', '10px')
    .attr('fill', '#666')
    .text('含保守域')
}

onMounted(() => drawOrfMap())
watch(() => props.result, () => nextTick(drawOrfMap))
</script>

<style scoped>
.orf-map-container {
  overflow-x: auto;
  padding: 0.5rem 0;
}
</style>
