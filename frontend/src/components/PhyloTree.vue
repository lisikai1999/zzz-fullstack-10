<template>
  <div class="tree-container" ref="container"></div>
</template>

<script setup>
import { ref, onMounted, watch, nextTick } from 'vue'
import * as d3 from 'd3'

const props = defineProps({
  treeData: Object,
  type: { type: String, default: 'rectangular' },
})

const container = ref(null)

function toHierarchy(node) {
  if (!node) return null
  const result = {
    name: node.name,
    branch_length: node.branch_length || 0,
  }
  if (node.children && node.children.length > 0) {
    result.children = node.children.map(toHierarchy)
  }
  return result
}

function drawTree() {
  if (!container.value || !props.treeData) return
  const el = container.value
  el.innerHTML = ''

  const data = toHierarchy(props.treeData)
  const root = d3.hierarchy(data)

  const width = 800
  const height = Math.max(400, root.leaves().length * 30)
  const margin = { top: 20, right: 200, bottom: 20, left: 40 }

  const svg = d3.select(el)
    .append('svg')
    .attr('width', width + margin.left + margin.right)
    .attr('height', height + margin.top + margin.bottom)

  const g = svg.append('g')
    .attr('transform', `translate(${margin.left}, ${margin.top})`)

  if (props.type === 'radial') {
    drawRadial(g, root, width, height)
  } else {
    drawRectangular(g, root, width, height)
  }
}

function drawRectangular(g, root, width, height) {
  const treeLayout = d3.cluster().size([height, width - 200])
  treeLayout(root)

  // Links (elbow connectors)
  g.selectAll('.link')
    .data(root.links())
    .join('path')
    .attr('class', 'link')
    .attr('d', d => `M${d.source.y},${d.source.x}
                      H${d.target.y}
                      V${d.target.x}`)
    .attr('fill', 'none')
    .attr('stroke', '#2e86c1')
    .attr('stroke-width', 2)

  // Nodes
  const nodes = g.selectAll('.node')
    .data(root.descendants())
    .join('g')
    .attr('class', 'node')
    .attr('transform', d => `translate(${d.y}, ${d.x})`)
    .style('cursor', 'pointer')
    .on('click', (event, d) => {
      if (d.children) {
        d._children = d.children
        d.children = null
      } else if (d._children) {
        d.children = d._children
        d._children = null
      }
      drawTree()
    })

  nodes.append('circle')
    .attr('r', 4)
    .attr('fill', d => d.children || d._children ? '#2e86c1' : '#27ae60')

  // Labels for leaves
  nodes.filter(d => !d.children && !d._children)
    .append('text')
    .attr('x', 10)
    .attr('dy', '0.35em')
    .attr('font-size', '12px')
    .attr('fill', '#333')
    .text(d => d.data.name)

  // Branch length labels
  nodes.filter(d => d.data.branch_length > 0)
    .append('text')
    .attr('x', -5)
    .attr('y', -10)
    .attr('font-size', '9px')
    .attr('fill', '#888')
    .attr('text-anchor', 'end')
    .text(d => d.data.branch_length.toFixed(3))
}

function drawRadial(g, root, width, height) {
  const radius = Math.min(width, height) / 2 - 80
  const treeLayout = d3.cluster().size([2 * Math.PI, radius])
  treeLayout(root)

  g.attr('transform', `translate(${width / 2 + 40}, ${height / 2 + 20})`)

  g.selectAll('.link')
    .data(root.links())
    .join('path')
    .attr('class', 'link')
    .attr('d', d3.linkRadial()
      .angle(d => d.x)
      .radius(d => d.y))
    .attr('fill', 'none')
    .attr('stroke', '#2e86c1')
    .attr('stroke-width', 1.5)

  const nodes = g.selectAll('.node')
    .data(root.descendants())
    .join('g')
    .attr('class', 'node')
    .attr('transform', d =>
      `rotate(${d.x * 180 / Math.PI - 90}) translate(${d.y}, 0)`)

  nodes.append('circle')
    .attr('r', 3)
    .attr('fill', d => d.children ? '#2e86c1' : '#27ae60')

  nodes.filter(d => !d.children)
    .append('text')
    .attr('dy', '0.31em')
    .attr('x', d => d.x < Math.PI ? 8 : -8)
    .attr('text-anchor', d => d.x < Math.PI ? 'start' : 'end')
    .attr('transform', d => d.x >= Math.PI ? 'rotate(180)' : null)
    .attr('font-size', '11px')
    .attr('fill', '#333')
    .text(d => d.data.name)
}

onMounted(() => drawTree())
watch(() => [props.treeData, props.type], () => nextTick(drawTree))
</script>

<style scoped>
.tree-container {
  overflow: auto;
  padding: 1rem 0;
  min-height: 400px;
}
</style>
