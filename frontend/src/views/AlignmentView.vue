<template>
  <div>
    <div class="card">
      <h2>双序列比对 (Pairwise Alignment)</h2>
      <div class="form-group">
        <label>序列 1 (DNA/蛋白质)</label>
        <textarea v-model="seq1" placeholder="输入序列，如 ATCGATCG..."></textarea>
      </div>
      <div class="form-group">
        <label>序列 2 (DNA/蛋白质)</label>
        <textarea v-model="seq2" placeholder="输入序列，如 ATCGATCG..."></textarea>
      </div>
      <div class="form-row">
        <div class="form-group">
          <label>算法</label>
          <select v-model="algorithm">
            <option value="nw">Needleman-Wunsch (全局比对)</option>
            <option value="sw">Smith-Waterman (局部比对)</option>
          </select>
        </div>
        <div class="form-group">
          <label>匹配分</label>
          <input type="number" v-model.number="matchScore" />
        </div>
        <div class="form-group">
          <label>错配分</label>
          <input type="number" v-model.number="mismatchScore" />
        </div>
        <div class="form-group">
          <label>Gap 罚分</label>
          <input type="number" v-model.number="gapScore" />
        </div>
      </div>
      <button class="btn btn-primary" @click="runAlignment" :disabled="loading">
        {{ loading ? '计算中...' : '运行比对' }}
      </button>
    </div>

    <div v-if="error" class="error">{{ error }}</div>

    <div v-if="result" class="card">
      <h2>比对结果 — {{ result.algorithm }}</h2>
      <div class="alignment-result">
        <div class="score-badge">得分: {{ result.score }}</div>
        <div class="aligned-seqs">
          <div class="seq-row">
            <span class="seq-label">Seq1:</span>
            <span class="seq-chars">
              <span v-for="(ch, i) in result.aligned_seq1" :key="'a'+i"
                :class="getCharClass(result.aligned_seq1[i], result.aligned_seq2[i])">{{ ch }}</span>
            </span>
          </div>
          <div class="seq-row match-row">
            <span class="seq-label"></span>
            <span class="seq-chars">
              <span v-for="(ch, i) in result.aligned_seq1" :key="'m'+i" class="match-char">
                {{ result.aligned_seq1[i] === result.aligned_seq2[i] ? '|' : (result.aligned_seq1[i] === '-' || result.aligned_seq2[i] === '-' ? ' ' : '.') }}
              </span>
            </span>
          </div>
          <div class="seq-row">
            <span class="seq-label">Seq2:</span>
            <span class="seq-chars">
              <span v-for="(ch, i) in result.aligned_seq2" :key="'b'+i"
                :class="getCharClass(result.aligned_seq1[i], result.aligned_seq2[i])">{{ ch }}</span>
            </span>
          </div>
        </div>
      </div>
    </div>

    <div v-if="result" class="card">
      <h2>DP 矩阵与回溯路径</h2>
      <p class="hint">颜色深浅表示分值大小，红色路径为最优回溯路径</p>
      <DPMatrix :result="result" />
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { pairwiseAlignment } from '../api'
import DPMatrix from '../components/DPMatrix.vue'

const seq1 = ref('ATCGTACGATCG')
const seq2 = ref('ATCGTAGATCG')
const algorithm = ref('nw')
const matchScore = ref(2)
const mismatchScore = ref(-1)
const gapScore = ref(-2)
const loading = ref(false)
const error = ref('')
const result = ref(null)

async function runAlignment() {
  loading.value = true
  error.value = ''
  result.value = null

  try {
    const resp = await pairwiseAlignment({
      seq1: seq1.value,
      seq2: seq2.value,
      algorithm: algorithm.value,
      match: matchScore.value,
      mismatch: mismatchScore.value,
      gap: gapScore.value,
    })
    result.value = resp.data
  } catch (e) {
    error.value = e.response?.data?.detail || '请求失败'
  } finally {
    loading.value = false
  }
}

function getCharClass(a, b) {
  if (a === b && a !== '-') return 'char-match'
  if (a === '-' || b === '-') return 'char-gap'
  return 'char-mismatch'
}
</script>

<style scoped>
.alignment-result {
  font-family: 'Courier New', monospace;
}

.score-badge {
  display: inline-block;
  background: #2e86c1;
  color: white;
  padding: 0.4rem 1rem;
  border-radius: 20px;
  font-weight: bold;
  margin-bottom: 1rem;
}

.aligned-seqs {
  background: #f8f9fa;
  padding: 1rem;
  border-radius: 8px;
  overflow-x: auto;
}

.seq-row {
  white-space: nowrap;
  line-height: 1.8;
}

.seq-label {
  display: inline-block;
  width: 50px;
  font-weight: bold;
  color: #555;
}

.seq-chars span {
  display: inline-block;
  width: 1.2em;
  text-align: center;
}

.char-match {
  background: #d4efdf;
  color: #1e8449;
  font-weight: bold;
}

.char-mismatch {
  background: #fadbd8;
  color: #c0392b;
}

.char-gap {
  background: #fef9e7;
  color: #7d6608;
}

.match-row {
  color: #888;
}

.hint {
  font-size: 0.85rem;
  color: #888;
  margin-bottom: 1rem;
}
</style>
