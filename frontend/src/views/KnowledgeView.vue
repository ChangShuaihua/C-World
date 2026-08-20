<script setup lang="ts">
import { onMounted } from 'vue'

import KnowledgeCard from '@/components/KnowledgeCard.vue'
import Sidebar from '@/components/Sidebar.vue'
import UploadPanel from '@/components/UploadPanel.vue'
import { useKnowledgeStore } from '@/store/knowledge'

const knowledgeStore = useKnowledgeStore()

onMounted(() => {
  knowledgeStore.loadFiles()
})

async function upload(file: File) {
  await knowledgeStore.upload(file)
}

async function remove(id: number) {
  await knowledgeStore.remove(id)
}
</script>

<template>
  <div class="flex h-full">
    <Sidebar />
    <main class="min-w-0 flex-1 overflow-y-auto px-8 py-8">
      <div class="mx-auto max-w-4xl">
        <h1 class="mb-1 text-2xl font-bold text-ink">知识库</h1>
        <p class="mb-6 text-sm text-ink/50">上传你的文档,构建私人知识库,让 AI 基于你的知识回答。</p>

        <UploadPanel @upload="upload" />

        <div v-if="knowledgeStore.loading" class="mt-8 text-center text-sm text-ink/40">加载中…</div>

        <div v-else-if="knowledgeStore.files.length" class="mt-8 grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3">
          <KnowledgeCard v-for="f in knowledgeStore.files" :key="f.id" :file="f" @delete="remove" />
        </div>

        <div v-else class="mt-8 text-center text-sm text-ink/40">还没有文档,上传第一个文件开始吧。</div>
      </div>
    </main>
  </div>
</template>
