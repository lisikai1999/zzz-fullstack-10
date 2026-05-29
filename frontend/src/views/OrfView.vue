<template>
  <div>
    <div class="card">
      <h2>ORF 查找 (Open Reading Frame Finder)</h2>
      <div class="form-group">
        <label>上传文件或直接输入 DNA 序列</label>
        <input type="file" @change="handleFile" accept=".fasta,.fa,.fna,.gb,.gbk" />
      </div>
      <div class="form-group">
        <label>DNA 序列</label>
        <textarea v-model="sequence" rows="5"
          placeholder="粘贴 DNA 序列 (仅 A, T, C, G, N)..."></textarea>
      </div>
      <div class="form-row">
        <div class="form-group">
          <label>最小 ORF 长度 (nt)</label>
          <input type="number" v-model.number="minLength" min="30" step="10" />
        </div>
        <div class="form-group">
          <label>起始密码子</label>
          <select v-model="startCodon">
            <option value="ATG">ATG (标准)</option>
            <option value="ALL">ATG + GTG + TTG (原核)</option>
          </select>
        </div>
      </div>
      <button class="btn btn-primary" @click="runOrfFind" :disabled="loading">
        {{ loading ? '分析中...' : '查找 ORF' }}
      </button>
    </div>

    <div v-if="error" class="error">{{ error }}</div>

    <div v-if="result" class="card">
      <h2>ORF 分布图 (共找到 {{ result.total_orfs }} 个 ORF)</h2>
      <OrfMap :result="result" />
    </div>

    <div v-if="result && result.orfs.length > 0" class="card">
      <h2>ORF 详细信息</h2>
      <div class="orf-list">
        <div v-for="(orf, idx) in result.orfs" :key="idx" class="orf-item"
          :class="{ expanded: expandedOrf === idx }" @click="expandedOrf = expandedOrf === idx ? -1 : idx">
          <div class="orf-header">
            <span class="orf-badge" :class="orf.strand === '+' ? 'strand-plus' : 'strand-minus'">
              {{ orf.strand }} Frame {{ orf.frame }}
            </span>
            <span class="orf-info">
              位置: {{ orf.start }}-{{ orf.end }} | {{ orf.length_nt }} nt | {{ orf.length_aa }} aa
            </span>
            <span v-if="orf.domains.length > 0" class="domain-count">
              {{ orf.domains.length }} 个保守域
            </span>
          </div>
          <div v-if="expandedOrf === idx" class="orf-detail">
            <div class="protein-seq">
              <strong>蛋白质序列:</strong>
              <code>{{ orf.protein }}</code>
            </div>
            <div v-if="orf.domains.length > 0" class="domains">
              <strong>保守域:</strong>
              <div v-for="(d, di) in orf.domains" :key="di" class="domain-item">
                <span class="domain-name">{{ d.name }}</span>
                <span class="domain-pos">位置 {{ d.start }}-{{ d.end }}: {{ d.match }}</span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { uploadForOrf, findOrfs } from '../api'
import OrfMap from '../components/OrfMap.vue'

const sequence = ref('')
const minLength = ref(100)
const startCodon = ref('ATG')
const loading = ref(false)
const error = ref('')
const result = ref(null)
const expandedOrf = ref(-1)

async function handleFile(e) {
  const file = e.target.files[0]
  if (!file) return
  error.value = ''
  try {
    const resp = await uploadForOrf(file)
    if (resp.data.sequences && resp.data.sequences.length > 0) {
      sequence.value = resp.data.sequences[0].sequence
    }
  } catch (e) {
    error.value = e.response?.data?.detail || '文件解析失败'
  }
}

async function runOrfFind() {
  loading.value = true
  error.value = ''
  result.value = null
  expandedOrf.value = -1

  const codons = startCodon.value === 'ALL' ? ['ATG', 'GTG', 'TTG'] : ['ATG']

  try {
    const resp = await findOrfs({
      sequence: sequence.value,
      min_length: minLength.value,
      start_codons: codons,
    })
    result.value = resp.data
  } catch (e) {
    error.value = e.response?.data?.detail || '分析失败'
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.orf-list {
  max-height: 600px;
  overflow-y: auto;
}

.orf-item {
  border: 1px solid #eee;
  border-radius: 8px;
  margin-bottom: 0.5rem;
  padding: 0.8rem 1rem;
  cursor: pointer;
  transition: all 0.2s;
}

.orf-item:hover {
  border-color: #2e86c1;
  background: #f8fbff;
}

.orf-item.expanded {
  border-color: #2e86c1;
  background: #f0f8ff;
}

.orf-header {
  display: flex;
  align-items: center;
  gap: 1rem;
  flex-wrap: wrap;
}

.orf-badge {
  padding: 0.2rem 0.6rem;
  border-radius: 4px;
  font-size: 0.8rem;
  font-weight: bold;
  font-family: monospace;
}

.strand-plus {
  background: #d5f5e3;
  color: #1e8449;
}

.strand-minus {
  background: #fadbd8;
  color: #c0392b;
}

.orf-info {
  font-size: 0.85rem;
  color: #555;
  font-family: monospace;
}

.domain-count {
  background: #fdebd0;
  color: #d35400;
  padding: 0.2rem 0.5rem;
  border-radius: 4px;
  font-size: 0.75rem;
  font-weight: bold;
}

.orf-detail {
  margin-top: 0.8rem;
  padding-top: 0.8rem;
  border-top: 1px solid #eee;
}

.protein-seq {
  margin-bottom: 0.5rem;
}

.protein-seq code {
  display: block;
  margin-top: 0.3rem;
  padding: 0.5rem;
  background: #f8f9fa;
  border-radius: 4px;
  font-size: 0.75rem;
  word-break: break-all;
  max-height: 120px;
  overflow-y: auto;
}

.domain-item {
  padding: 0.3rem 0;
  font-size: 0.85rem;
}

.domain-name {
  font-weight: bold;
  color: #d35400;
  margin-right: 0.5rem;
}

.domain-pos {
  font-family: monospace;
  font-size: 0.8rem;
  color: #666;
}
</style>
