<script setup lang="ts">
import { computed } from 'vue'

import type { Message } from '@/api/chat'
import { renderMarkdown } from '@/utils/markdown'

const props = defineProps<{
  message: Message
  streaming?: boolean
}>()

const isUser = computed(() => props.message.role === 'user')
const contentHtml = computed(() => renderMarkdown(props.message.content))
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
        class="rounded-2xl px-4 py-3"
        :class="isUser ? 'rounded-tr-sm bg-wisdom text-paper' : 'rounded-tl-sm bg-white/70 text-ink shadow-sm'"
      >
        <div v-if="isUser" class="whitespace-pre-wrap leading-relaxed">{{ message.content }}</div>
        <div v-else class="markdown-body" v-html="contentHtml" />
        <span v-if="streaming && !message.content" class="inline-block h-4 w-1 animate-pulse bg-ink/40" />
      </div>
    </div>
  </div>
</template>
