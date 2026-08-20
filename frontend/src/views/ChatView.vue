<script setup lang="ts">
import { buildStreamUrl } from '@/api/chat'
import ChatInput from '@/components/ChatInput.vue'
import ChatWindow from '@/components/ChatWindow.vue'
import Sidebar from '@/components/Sidebar.vue'
import { useChatStore } from '@/store/chat'

const chatStore = useChatStore()

function send(payload: { text: string; useKnowledge: boolean }) {
  if (!payload.text.trim() || chatStore.streaming) return
  doSend(payload.text, payload.useKnowledge)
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

  const source = new EventSource(buildStreamUrl(text, conversationId, useKnowledge))

  source.onmessage = (e) => {
    if (e.data === '[DONE]') {
      source.close()
      chatStore.streaming = false
      chatStore.loadConversations()
      return
    }
    try {
      const { delta } = JSON.parse(e.data)
      const msg = chatStore.messages.find((m) => m.id === assistantId)
      if (msg) msg.content += delta
    } catch {
      /* 忽略非 JSON 帧 */
    }
  }

  source.onerror = () => {
    source.close()
    chatStore.streaming = false
  }
}
</script>

<template>
  <div class="flex h-full">
    <Sidebar />
    <main class="flex min-w-0 flex-1 flex-col">
      <ChatWindow :messages="chatStore.messages" :streaming="chatStore.streaming" />
      <ChatInput :streaming="chatStore.streaming" @send="send" />
    </main>
  </div>
</template>
