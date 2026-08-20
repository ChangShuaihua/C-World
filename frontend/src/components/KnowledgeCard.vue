<script setup lang="ts">
import { computed } from 'vue'

import type { KnowledgeFile } from '@/api/knowledge'

const props = defineProps<{ file: KnowledgeFile }>()
const emit = defineEmits<{ (e: 'delete', id: number): void }>()

const ext = computed(() => props.file.filename.split('.').pop()?.toUpperCase() || 'FILE')

const statusText = computed(() => {
  switch (props.file.status) {
    case 'done':
      return '已就绪'
    case 'failed':
      return '解析失败'
    default:
      return '解析中'
  }
})

const statusColor = computed(() => {
  switch (props.file.status) {
    case 'done':
      return 'text-wisdom'
    case 'failed':
      return 'text-cinnabar'
    default:
      return 'text-ink/40'
  }
})
</script>

<template>
  <div class="group rounded-2xl border border-ink/10 bg-white/70 p-4 shadow-sm transition hover:shadow-md">
    <div class="flex items-start justify-between gap-3">
      <div class="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl bg-ink/5 text-xs font-bold text-ink/60">
        {{ ext }}
      </div>
      <button
        class="text-ink/30 opacity-0 transition hover:text-cinnabar group-hover:opacity-100"
        title="删除"
        @click="emit('delete', file.id)"
      >
        ✕
      </button>
    </div>

    <p class="mt-3 truncate text-sm font-medium text-ink" :title="file.filename">{{ file.filename }}</p>

    <div class="mt-3 flex items-center justify-between text-xs">
      <span class="font-medium" :class="statusColor">{{ statusText }}</span>
      <span class="text-ink/40">{{ file.chunk_count }} 个片段</span>
    </div>
  </div>
</template>
