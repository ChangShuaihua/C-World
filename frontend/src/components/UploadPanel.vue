<script setup lang="ts">
import { ref } from 'vue'

const emit = defineEmits<{ (e: 'upload', file: File): void }>()

defineProps<{ disabled?: boolean }>()

const inputRef = ref<HTMLInputElement | null>(null)
const dragging = ref(false)

function pick() {
  inputRef.value?.click()
}

function onFileChange(e: Event) {
  const file = (e.target as HTMLInputElement).files?.[0]
  if (file) emit('upload', file)
  ;(e.target as HTMLInputElement).value = ''
}

function onDrop(e: DragEvent) {
  dragging.value = false
  const file = e.dataTransfer?.files?.[0]
  if (file) emit('upload', file)
}
</script>

<template>
  <div
    class="flex cursor-pointer flex-col items-center justify-center rounded-2xl border-2 border-dashed border-ink/15 bg-white/50 px-6 py-12 text-center transition"
    :class="[
      dragging ? 'border-wisdom bg-wisdom/5' : 'hover:border-wisdom/40',
      disabled ? 'pointer-events-none opacity-50' : '',
    ]"
    @click="pick"
    @dragover.prevent="dragging = true"
    @dragleave.prevent="dragging = false"
    @drop.prevent="onDrop"
  >
    <div class="mb-3 text-4xl">📄</div>
    <p class="mb-1 text-sm font-medium text-ink">点击或拖拽上传文档</p>
    <p class="text-xs text-ink/40">支持 PDF / Word / Markdown / TXT</p>
    <input ref="inputRef" type="file" class="hidden" accept=".pdf,.docx,.doc,.md,.markdown,.txt" @change="onFileChange" />
  </div>
</template>
