import http from './http'

export interface KnowledgeFile {
  id: number
  filename: string
  status: 'processing' | 'done' | 'failed'
  chunk_count: number
  create_time: string
}

export function listFiles() {
  return http.get<KnowledgeFile[]>('/knowledge/list')
}

export function uploadFile(file: File) {
  const form = new FormData()
  form.append('file', file)
  return http.post<KnowledgeFile>('/knowledge/upload', form, {
    headers: { 'Content-Type': 'multipart/form-data' },
  })
}

export function deleteFile(id: number) {
  return http.delete(`/knowledge/${id}`)
}
