<script setup lang="ts">
import { ref } from 'vue'

import { streamChat } from '@/api/chat'
import ChatInput from '@/components/ChatInput.vue'
import ChatWindow from '@/components/ChatWindow.vue'
import Sidebar from '@/components/Sidebar.vue'
import { useChatStore } from '@/store/chat'

const chatStore = useChatStore()
const abortController = ref<AbortController | null>(null)

function send(payload: { text: string; useKnowledge: boolean }) {
  if (!payload.text.trim() || chatStore.streaming) return
  doSend(payload.text, payload.useKnowledge)
}

function stop() {
  abortController.value?.abort()
}

async function doSend(text: string, useKnowledge: boolean) {
  if (!chatStore.currentConversationId) {
    await chatStore.newConversation()
  }
  const conversationId = chatStore.currentConversationId!

  const now = Date.now()
  chatStore.messages.push({ id: now, role: 'user', content: text, create_time: new Date().toISOString() })
  const assistantId = now + 1
  chatStore.messages.push({ id: assistantId, role: 'assistant', content: '', create_time: new Date().toISOString() })
  chatStore.streaming = true

  abortController.value = new AbortController()

  try {
    await streamChat({
      message: text,
      conversationId,
      useKnowledge,
      signal: abortController.value.signal,
      onDelta: (delta) => {
        const msg = chatStore.messages.find((m) => m.id === assistantId)
        if (msg) msg.content += delta
      },
    })
  } catch (e: any) {
    if (e?.name !== 'AbortError') {
      const msg = chatStore.messages.find((m) => m.id === assistantId)
      if (msg && !msg.content) {
        msg.content = '⚠️ 生成失败,请稍后重试'
      }
    }
  } finally {
    chatStore.streaming = false
    abortController.value = null
    chatStore.loadConversations()
  }
}
</script>

<template>
  <div class="flex h-full">
    <Sidebar />
    <main class="flex min-w-0 flex-1 flex-col">
      <ChatWindow :messages="chatStore.messages" :streaming="chatStore.streaming" />
      <ChatInput :streaming="chatStore.streaming" @send="send" @stop="stop" />
    </main>
  </div>
</template>
