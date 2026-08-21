<script setup lang="ts">
import { nextTick, ref, watch } from 'vue'

import type { Message } from '@/api/chat'
import MessageCard from '@/components/MessageCard.vue'

const props = defineProps<{
  messages: Message[]
  streaming: boolean
}>()

const listRef = ref<HTMLElement | null>(null)

async function scrollToBottom() {
  await nextTick()
  if (listRef.value) {
    listRef.value.scrollTop = listRef.value.scrollHeight
  }
}

// 只监听消息数量变化和最后一条消息的内容,避免每次 token 都全量遍历
watch(() => props.messages.length, scrollToBottom)
watch(
  () => props.messages[props.messages.length - 1]?.content,
  scrollToBottom,
)
</script>

<template>
  <div ref="listRef" class="flex-1 overflow-y-auto px-6 py-6">
    <div v-if="!messages.length" class="flex h-full flex-col items-center justify-center text-center">
      <div class="mb-4 h-12 w-12 rounded-2xl bg-gradient-to-br from-wisdom to-ai-end text-3xl font-bold leading-[3rem] text-paper">
        C
      </div>
      <h2 class="mb-2 text-xl font-semibold">你好,我是 C World</h2>
      <p class="max-w-md text-sm text-ink/50">
        连接 · 认知 · 创造。问我任何问题,或开启「知识库」上传文档,让我基于你的知识回答。
      </p>
    </div>

    <div v-else class="mx-auto flex max-w-3xl flex-col gap-5">
      <MessageCard
        v-for="(m, index) in messages"
        :key="m.id"
        :message="m"
        :streaming="streaming"
        :active-streaming="streaming && index === messages.length - 1 && m.role === 'assistant'"
      />
    </div>
  </div>
</template>
