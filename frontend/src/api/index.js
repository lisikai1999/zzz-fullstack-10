import axios from 'axios'

const api = axios.create({
  baseURL: '/api',
  timeout: 120000,
})

export function pairwiseAlignment(data) {
  return api.post('/alignment/pairwise', data)
}

export function uploadForPhylo(file) {
  const formData = new FormData()
  formData.append('file', file)
  return api.post('/phylo/upload', formData)
}

export function buildTree(data) {
  return api.post('/phylo/tree', data)
}

export function uploadForOrf(file) {
  const formData = new FormData()
  formData.append('file', file)
  return api.post('/orf/upload', formData)
}

export function findOrfs(data) {
  return api.post('/orf/find', data)
}

export function translateSeq(data) {
  return api.post('/orf/translate', data)
}
