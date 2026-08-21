import { defineStore } from 'pinia'

import {
  createConversation,
  deleteConversation,
  getMessages,
  listConversations,
  renameConversation,
  type Conversation,
  type Message,
} from '@/api/chat'

export const useChatStore = defineStore('chat', {
  state: () => ({
    conversations: [] as Conversation[],
    currentConversationId: null as number | null,
    messages: [] as Message[],
    streaming: false,
  }),
  actions: {
    async loadConversations() {
      const { data } = await listConversations()
      this.conversations = data
    },
    async newConversation() {
      const { data } = await createConversation()
      this.currentConversationId = data.id
      this.messages = []
      await this.loadConversations()
      return data
    },
    async selectConversation(id: number) {
      this.currentConversationId = id
      const { data } = await getMessages(id)
      this.messages = data
    },
    async renameConversation(id: number, title: string) {
      await renameConversation(id, title)
      const conv = this.conversations.find((c) => c.id === id)
      if (conv) conv.title = title
    },
    async removeConversation(id: number) {
      await deleteConversation(id)
      this.conversations = this.conversations.filter((c) => c.id !== id)
      if (this.currentConversationId === id) {
        this.currentConversationId = null
        this.messages = []
      }
    },
  },
})
