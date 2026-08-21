<script setup lang="ts">
import { nextTick, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'

import Logo from '@/components/Logo.vue'
import { useAuthStore } from '@/store/auth'
import { useChatStore } from '@/store/chat'

const router = useRouter()
const authStore = useAuthStore()
const chatStore = useChatStore()

const editingId = ref<number | null>(null)
const editTitle = ref('')
const editInputRef = ref<HTMLInputElement | null>(null)

onMounted(() => {
  chatStore.loadConversations()
})

function newChat() {
  chatStore.newConversation()
}

function selectConversation(id: number) {
  if (editingId.value === id) return
  chatStore.selectConversation(id)
}

function startEdit(id: number, title: string) {
  editingId.value = id
  editTitle.value = title
  nextTick(() => editInputRef.value?.focus())
}

function confirmEdit() {
  if (editingId.value === null) return
  const title = editTitle.value.trim()
  if (title) {
    chatStore.renameConversation(editingId.value, title)
  }
  editingId.value = null
}

function cancelEdit() {
  editingId.value = null
}

function removeConversation(id: number) {
  if (!confirm('确定删除这个会话吗?')) return
  chatStore.removeConversation(id)
}

function logout() {
  authStore.logout()
  router.push('/login')
}
</script>

<template>
  <aside class="flex h-full w-64 flex-col border-r border-ink/10 bg-white/50">
    <div class="p-4">
      <Logo />
    </div>

    <div class="px-3">
      <button
        class="mb-3 flex w-full items-center justify-center gap-2 rounded-xl bg-gradient-to-r from-wisdom to-ai-end py-2.5 text-sm font-medium text-paper transition hover:opacity-90"
        @click="newChat"
      >
        <span class="text-base leading-none">+</span> 新建会话
      </button>

      <router-link
        to="/knowledge"
        class="mb-4 flex items-center gap-2 rounded-xl px-3 py-2 text-sm text-ink/70 transition hover:bg-ink/5 hover:text-ink"
      >
        <span>📚</span> 知识库
      </router-link>
    </div>

    <div class="min-h-0 flex-1 overflow-y-auto px-3 pb-3">
      <p class="mb-2 px-2 text-xs font-medium uppercase tracking-wider text-ink/40">历史会话</p>
      <ul class="space-y-1">
        <li v-for="c in chatStore.conversations" :key="c.id" class="group relative">
          <!-- 编辑模式 -->
          <div v-if="editingId === c.id" class="flex items-center gap-1 rounded-lg bg-ink/5 px-2 py-1.5">
            <input
              ref="editInputRef"
              v-model="editTitle"
              class="min-w-0 flex-1 bg-transparent text-sm outline-none"
              @keydown.enter="confirmEdit"
              @keydown.escape="cancelEdit"
              @blur="confirmEdit"
            />
          </div>
          <!-- 普通模式 -->
          <div v-else class="flex items-center">
            <button
              class="min-w-0 flex-1 truncate rounded-lg px-3 py-2 text-left text-sm transition hover:bg-ink/5"
              :class="c.id === chatStore.currentConversationId ? 'bg-ink/8 font-medium' : 'text-ink/70'"
              @click="selectConversation(c.id)"
            >
              {{ c.title }}
            </button>
            <div class="flex shrink-0 items-center gap-0.5 pr-1 opacity-0 transition group-hover:opacity-100">
              <button
                class="rounded p-1 text-ink/40 transition hover:bg-ink/10 hover:text-ink"
                title="重命名"
                @click.stop="startEdit(c.id, c.title)"
              >
                ✎
              </button>
              <button
                class="rounded p-1 text-ink/40 transition hover:bg-cinnabar/10 hover:text-cinnabar"
                title="删除"
                @click.stop="removeConversation(c.id)"
              >
                ✕
              </button>
            </div>
          </div>
        </li>
        <li v-if="!chatStore.conversations.length" class="px-3 py-6 text-center text-xs text-ink/40">
          暂无会话
        </li>
      </ul>
    </div>

    <div class="border-t border-ink/10 p-3">
      <div class="flex items-center justify-between">
        <span class="truncate text-sm text-ink/70">{{ authStore.user?.username }}</span>
        <button class="text-xs text-ink/40 transition hover:text-cinnabar" @click="logout">退出</button>
      </div>
    </div>
  </aside>
</template>
