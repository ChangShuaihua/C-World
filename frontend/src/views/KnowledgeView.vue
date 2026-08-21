<script setup lang="ts">
import { computed, onMounted, onUnmounted, ref } from 'vue'

import KnowledgeCard from '@/components/KnowledgeCard.vue'
import Sidebar from '@/components/Sidebar.vue'
import UploadPanel from '@/components/UploadPanel.vue'
import { useKnowledgeStore } from '@/store/knowledge'

const knowledgeStore = useKnowledgeStore()
const uploading = ref(false)
const uploadError = ref('')
let pollTimer: ReturnType<typeof setInterval> | null = null

const hasProcessing = computed(() => knowledgeStore.files.some((f) => f.status === 'processing'))

function startPolling() {
  if (pollTimer) return
  pollTimer = setInterval(() => {
    knowledgeStore.loadFiles()
  }, 3000)
}

function stopPolling() {
  if (pollTimer) {
    clearInterval(pollTimer)
    pollTimer = null
  }
}

// 监听是否有 processing 文件,自动启停轮询
function checkPolling() {
  if (hasProcessing.value) {
    startPolling()
  } else {
    stopPolling()
  }
}

onMounted(async () => {
  await knowledgeStore.loadFiles()
  checkPolling()
})

onUnmounted(() => {
  stopPolling()
})

async function upload(file: File) {
  uploading.value = true
  uploadError.value = ''
  try {
    await knowledgeStore.upload(file)
    startPolling() // 上传后立即开始轮询
  } catch (e: any) {
    uploadError.value = e?.response?.data?.detail || '上传失败,请重试'
  } finally {
    uploading.value = false
  }
}

async function remove(id: number) {
  await knowledgeStore.remove(id)
  checkPolling()
}
</script>

<template>
  <div class="flex h-full">
    <Sidebar />
    <main class="min-w-0 flex-1 overflow-y-auto px-8 py-8">
      <div class="mx-auto max-w-4xl">
        <h1 class="mb-1 text-2xl font-bold text-ink">知识库</h1>
        <p class="mb-6 text-sm text-ink/50">上传你的文档,构建私人知识库,让 AI 基于你的知识回答。</p>

        <UploadPanel @upload="upload" :disabled="uploading" />

        <p v-if="uploadError" class="mt-3 text-center text-xs text-cinnabar">{{ uploadError }}</p>
        <p v-if="uploading" class="mt-3 text-center text-xs text-ink/50">上传中…</p>
        <p v-if="hasProcessing && !uploading" class="mt-3 text-center text-xs text-ink/40">
          文档解析中,页面将自动刷新状态…
        </p>

        <div v-if="knowledgeStore.loading" class="mt-8 text-center text-sm text-ink/40">加载中…</div>

        <div v-else-if="knowledgeStore.files.length" class="mt-8 grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3">
          <KnowledgeCard v-for="f in knowledgeStore.files" :key="f.id" :file="f" @delete="remove" />
        </div>

        <div v-else class="mt-8 text-center text-sm text-ink/40">还没有文档,上传第一个文件开始吧。</div>
      </div>
    </main>
  </div>
</template>
