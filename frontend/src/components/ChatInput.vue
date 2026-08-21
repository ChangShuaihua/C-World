<script setup lang="ts">
import { ref } from 'vue'

const emit = defineEmits<{
  (e: 'send', payload: { text: string; useKnowledge: boolean }): void
  (e: 'stop'): void
}>()

defineProps<{ streaming: boolean }>()

const text = ref('')
const useKnowledge = ref(false)

function submit() {
  const value = text.value.trim()
  if (!value) return
  emit('send', { text: value, useKnowledge: useKnowledge.value })
  text.value = ''
}
</script>

<template>
  <div class="border-t border-ink/10 bg-paper/80 px-6 py-4 backdrop-blur">
    <div class="mx-auto max-w-3xl">
      <div class="rounded-3xl border border-ink/10 bg-white/80 p-2 shadow-lg focus-within:border-wisdom/40">
        <textarea
          v-model="text"
          rows="1"
          placeholder="输入问题,Enter 发送(Shift+Enter 换行)"
          class="block w-full resize-none bg-transparent px-3 py-2 text-sm outline-none placeholder:text-ink/30"
          @keydown.enter.exact.prevent="submit"
        />
        <div class="flex items-center justify-between px-2 pb-1">
          <button
            class="rounded-full px-3 py-1 text-xs font-medium transition"
            :class="useKnowledge ? 'bg-wisdom/10 text-wisdom' : 'text-ink/50 hover:bg-ink/5'"
            title="基于知识库回答"
            @click="useKnowledge = !useKnowledge"
          >
            📚 知识库问答{{ useKnowledge ? ' 开' : '' }}
          </button>
          <button
            v-if="streaming"
            class="rounded-xl bg-ink/10 px-4 py-2 text-sm font-medium text-ink transition hover:bg-ink/15"
            @click="emit('stop')"
          >
            停止
          </button>
          <button
            v-else
            class="rounded-xl bg-gradient-to-r from-wisdom to-ai-end px-4 py-2 text-sm font-medium text-paper transition hover:opacity-90 disabled:cursor-not-allowed disabled:opacity-50"
            :disabled="!text.trim()"
            @click="submit"
          >
            发送
          </button>
        </div>
      </div>
    </div>
  </div>
</template>
