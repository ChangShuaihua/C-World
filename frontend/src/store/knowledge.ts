import { defineStore } from 'pinia'

import { deleteFile, listFiles, uploadFile, type KnowledgeFile } from '@/api/knowledge'

export const useKnowledgeStore = defineStore('knowledge', {
  state: () => ({
    files: [] as KnowledgeFile[],
    loading: false,
  }),
  actions: {
    async loadFiles() {
      this.loading = true
      try {
        const { data } = await listFiles()
        this.files = data
      } finally {
        this.loading = false
      }
    },
    async upload(file: File) {
      await uploadFile(file)
      await this.loadFiles()
    },
    async remove(id: number) {
      await deleteFile(id)
      await this.loadFiles()
    },
  },
})
