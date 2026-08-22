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

export function renameConversation(id: number, title: string) {
  return http.patch<Conversation>(`/chat/conversations/${id}`, { title })
}

export function deleteConversation(id: number) {
  return http.delete(`/chat/conversations/${id}`)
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

export interface StreamChatOptions {
  message: string
  conversationId?: number
  /** 每个 token 到达时的回调 */
  onDelta?: (delta: string) => void | Promise<void>
  onToolEvent?: (event: { type: string; name: string; arguments?: Record<string, unknown>; message?: string; success?: boolean }) => void
  onStatus?: (status: string) => void
  /** 用于中止请求 */
  signal?: AbortSignal
}

/**
 * 流式问答:fetch + ReadableStream 手动解析 SSE。
 * 相比 EventSource,支持 Authorization header(token 不泄露到 URL)和 AbortController(可停止生成)。
 */
export async function streamChat({ message, conversationId, onDelta, onToolEvent, onStatus, signal }: StreamChatOptions): Promise<void> {
  const base = import.meta.env.VITE_API_BASE || '/api'
  const token = localStorage.getItem('cworld_token')

  const response = await fetch(`${base}/chat/stream`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      Authorization: token ? `Bearer ${token}` : '',
    },
    body: JSON.stringify({
      message,
      conversation_id: conversationId,
    }),
    signal,
  })

  if (!response.ok) {
    if (response.status === 401) {
      localStorage.removeItem('cworld_token')
      if (window.location.pathname !== '/login') {
        window.location.href = '/login'
      }
    }
    throw new Error(`HTTP ${response.status}`)
  }

  const reader = response.body?.getReader()
  if (!reader) throw new Error('响应体为空')

  const decoder = new TextDecoder()
  let buffer = ''

  while (true) {
    const { done, value } = await reader.read()
    if (done) break

    buffer += decoder.decode(value, { stream: true })

    // SSE 消息以 \n\n 分隔
    const parts = buffer.split('\n\n')
    buffer = parts.pop() || ''

    for (const part of parts) {
      const lines = part.split('\n')
      let eventType = 'message'
      for (const line of lines) {
        if (line.startsWith('event: ')) eventType = line.slice(7)
        if (line.startsWith('data: ')) {
          const data = line.slice(6)
          if (data === '[DONE]') return
          try {
            const payload = JSON.parse(data)
            if (eventType === 'thinking') onStatus?.(payload.status || '正在思考...')
            if (eventType.startsWith('tool_')) onToolEvent?.({ type: eventType, ...payload })
            const { delta } = payload
            if (delta) await onDelta?.(delta)
          } catch {
            /* 忽略非 JSON 帧 */
          }
        }
      }
    }
  }
}
