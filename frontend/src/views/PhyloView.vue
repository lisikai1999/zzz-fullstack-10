<template>
  <div>
    <div class="card">
      <h2>系统发育树构建</h2>
      <div class="form-group">
        <label>上传多序列文件 (FASTA/GenBank, ≥3条序列)</label>
        <input type="file" @change="handleFile" accept=".fasta,.fa,.fna,.gb,.gbk" />
      </div>
      <div v-if="sequences.length > 0" class="seq-list">
        <p>已加载 {{ sequences.length }} 条序列:</p>
        <ul>
          <li v-for="s in sequences" :key="s.id">
            <strong>{{ s.id }}</strong> ({{ s.length }} bp)
          </li>
        </ul>
      </div>
      <div class="form-row" v-if="sequences.length >= 3">
        <div class="form-group">
          <label>建树方法</label>
          <select v-model="method">
            <option value="upgma">UPGMA</option>
            <option value="nj">Neighbor-Joining</option>
          </select>
        </div>
      </div>
      <button class="btn btn-primary" @click="runTree"
        :disabled="loading || sequences.length < 3">
        {{ loading ? '计算中 (可能需要较长时间)...' : '构建进化树' }}
      </button>
    </div>

    <div v-if="error" class="error">{{ error }}</div>

    <div v-if="result" class="card">
      <h2>{{ result.method }} 进化树</h2>
      <div class="tree-controls">
        <button class="btn btn-primary" @click="treeType = 'rectangular'"
          :class="{ active: treeType === 'rectangular' }">矩形树</button>
        <button class="btn btn-primary" @click="treeType = 'radial'"
          :class="{ active: treeType === 'radial' }">辐射树</button>
      </div>
      <PhyloTree :treeData="result.tree" :type="treeType" />
    </div>

    <div v-if="result" class="card">
      <h2>距离矩阵</h2>
      <div class="matrix-table-wrap">
        <table class="matrix-table">
          <thead>
            <tr>
              <th></th>
              <th v-for="label in result.labels" :key="label">{{ label }}</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="(row, i) in result.distance_matrix" :key="i">
              <th>{{ result.labels[i] }}</th>
              <td v-for="(val, j) in row" :key="j"
                :style="{ background: `rgba(46,134,193,${val})` }">
                {{ val.toFixed(3) }}
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { uploadForPhylo, buildTree } from '../api'
import PhyloTree from '../components/PhyloTree.vue'

const sequences = ref([])
const method = ref('upgma')
const loading = ref(false)
const error = ref('')
const result = ref(null)
const treeType = ref('rectangular')

async function handleFile(e) {
  const file = e.target.files[0]
  if (!file) return
  error.value = ''
  try {
    const resp = await uploadForPhylo(file)
    sequences.value = resp.data.sequences
  } catch (e) {
    error.value = e.response?.data?.detail || '文件解析失败'
  }
}

async function runTree() {
  loading.value = true
  error.value = ''
  result.value = null
  try {
    const resp = await buildTree({
      sequences: sequences.value,
      method: method.value,
    })
    result.value = resp.data
  } catch (e) {
    error.value = e.response?.data?.detail || '建树失败'
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.seq-list {
  background: #f8f9fa;
  padding: 1rem;
  border-radius: 8px;
  margin-bottom: 1rem;
}

.seq-list ul {
  list-style: none;
  padding: 0;
  margin-top: 0.5rem;
}

.seq-list li {
  padding: 0.3rem 0;
  font-family: monospace;
  font-size: 0.85rem;
}

.tree-controls {
  display: flex;
  gap: 0.5rem;
  margin-bottom: 1rem;
}

.tree-controls .btn.active {
  background: #1a5276;
}

.matrix-table-wrap {
  overflow-x: auto;
}

.matrix-table {
  border-collapse: collapse;
  font-size: 0.8rem;
  font-family: monospace;
}

.matrix-table th, .matrix-table td {
  padding: 0.4rem 0.6rem;
  border: 1px solid #eee;
  text-align: center;
}

.matrix-table th {
  background: #f0f0f0;
  font-weight: bold;
}

.matrix-table td {
  color: white;
  text-shadow: 0 0 2px rgba(0,0,0,0.5);
}
</style>
