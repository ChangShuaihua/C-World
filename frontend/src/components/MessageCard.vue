<script setup lang="ts">
import { computed, ref } from 'vue'

import type { Message } from '@/api/chat'
import { renderMarkdown } from '@/utils/markdown'

const props = defineProps<{
  message: Message
  streaming?: boolean
  /** 当前这条消息是否正在流式输出(流式时用纯文本渲染,避免每个 token 都重新解析 Markdown) */
  activeStreaming?: boolean
}>()

const isUser = computed(() => props.message.role === 'user')
// 仅在非流式状态下解析 Markdown,流式输出时用纯文本
const contentHtml = computed(() => {
  if (props.activeStreaming) return ''
  return renderMarkdown(props.message.content)
})

const copied = ref(false)
async function copyContent() {
  try {
    await navigator.clipboard.writeText(props.message.content)
    copied.value = true
    setTimeout(() => (copied.value = false), 1500)
  } catch {
    /* 忽略复制失败 */
  }
}
</script>

<template>
  <div class="flex gap-3" :class="isUser ? 'flex-row-reverse' : ''">
    <!-- 头像 -->
    <div
      class="mt-0.5 flex h-8 w-8 shrink-0 items-center justify-center rounded-full text-sm font-bold"
      :class="isUser ? 'bg-ink/10 text-ink' : 'bg-gradient-to-br from-wisdom to-ai-end text-paper'"
    >
      {{ isUser ? 'U' : 'C' }}
    </div>

    <!-- 气泡 -->
    <div class="max-w-[78%]">
      <div
        class="group relative rounded-2xl px-4 py-3"
        :class="isUser ? 'rounded-tr-sm bg-wisdom text-paper' : 'rounded-tl-sm bg-white/70 text-ink shadow-sm'"
      >
        <div v-if="isUser" class="whitespace-pre-wrap leading-relaxed">{{ message.content }}</div>
        <!-- 流式输出中:纯文本渲染,性能最优 -->
        <div v-else-if="activeStreaming" class="whitespace-pre-wrap leading-relaxed">{{ message.content }}</div>
        <!-- 流式结束:Markdown 渲染 -->
        <div v-else class="markdown-body" v-html="contentHtml" />
        <span v-if="streaming && !message.content" class="inline-block h-4 w-1 animate-pulse bg-ink/40" />

        <!-- 复制按钮(仅 assistant 非流式消息) -->
        <button
          v-if="!isUser && !activeStreaming && message.content"
          class="absolute -top-2 right-2 rounded-md bg-white px-1.5 py-0.5 text-[10px] text-ink/40 opacity-0 shadow transition hover:text-ink group-hover:opacity-100"
          @click="copyContent"
        >
          {{ copied ? '已复制' : '复制' }}
        </button>
      </div>
    </div>
  </div>
</template>
