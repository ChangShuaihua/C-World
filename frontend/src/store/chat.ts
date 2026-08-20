import { defineStore } from 'pinia'

import {
  createConversation,
  getMessages,
  listConversations,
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
  },
})
