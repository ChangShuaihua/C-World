import http from './http'

export interface Conversation {
  id: number
  title: string
  create_time: string
}

export interface Message {
  id: number
  role: 'user' | 'assistant'
  content: string
  create_time: string
}

export function listConversations() {
  return http.get<Conversation[]>('/chat/conversations')
}

export function createConversation(title?: string) {
  return http.post<Conversation>('/chat/conversations', { title })
}

export function getMessages(conversationId: number) {
  return http.get<Message[]>(`/chat/conversations/${conversationId}/messages`)
}

export function chat(message: string, conversationId?: number, useKnowledge = false) {
  return http.post('/chat', {
    message,
    conversation_id: conversationId,
    use_knowledge: useKnowledge,
  })
}

/** 构造 SSE 流地址(EventSource 无法带 header,token 走 query)。 */
export function buildStreamUrl(message: string, conversationId?: number, useKnowledge = false) {
  const base = import.meta.env.VITE_API_BASE || '/api'
  const params = new URLSearchParams({ message })
  if (conversationId) params.set('conversation_id', String(conversationId))
  if (useKnowledge) params.set('use_knowledge', 'true')
  const token = localStorage.getItem('cworld_token')
  if (token) params.set('token', token)
  return `${base}/chat/stream?${params.toString()}`
}
