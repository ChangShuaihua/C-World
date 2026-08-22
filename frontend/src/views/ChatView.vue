<script setup lang="ts">
import { ref } from 'vue'

import { streamChat } from '@/api/chat'
import ChatInput from '@/components/ChatInput.vue'
import ChatWindow from '@/components/ChatWindow.vue'
import Sidebar from '@/components/Sidebar.vue'
import { useChatStore } from '@/store/chat'

const chatStore = useChatStore()
const agentStatus = ref('')
const abortController = ref<AbortController | null>(null)

function send(payload: { text: string }) {
  if (!payload.text.trim() || chatStore.streaming) return
  doSend(payload.text)
}

function stop() {
  abortController.value?.abort()
}

async function doSend(text: string) {
  agentStatus.value = '正在思考...'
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
      signal: abortController.value.signal,
      onDelta: async (delta) => {
        agentStatus.value = '正在生成回答...'
        const msg = chatStore.messages.find((m) => m.id === assistantId)
        if (msg) msg.content += delta
        await new Promise((resolve) => setTimeout(resolve, 24))
      },
      onToolEvent: (event) => {
        if (event.type === 'tool_start') console.info(`[tool:start] ${event.name}`, event.arguments)
        if (event.type === 'tool_result') console.info(`[tool:result] ${event.name}`)
        if (event.type === 'tool_error') console.warn(`[tool:error] ${event.name}`, event.message)
      },
      onStatus: (status) => { agentStatus.value = status },
    })
  } catch (e: any) {
    if (e?.name !== 'AbortError') {
      const msg = chatStore.messages.find((m) => m.id === assistantId)
      if (msg && !msg.content) {
        msg.content = '⚠️ 生成失败,请稍后重试'
      }
    }
  } finally {
    agentStatus.value = ''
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
      <div v-if="agentStatus" class="border-b border-ink/5 bg-paper/70 px-6 py-2 text-center text-xs text-ink/45">{{ agentStatus }}</div>
      <ChatWindow :messages="chatStore.messages" :streaming="chatStore.streaming" />
      <ChatInput :streaming="chatStore.streaming" @send="send" @stop="stop" />
    </main>
  </div>
</template>
