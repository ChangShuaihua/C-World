<script setup lang="ts">
import { ref } from 'vue'
import { useRouter } from 'vue-router'

import Logo from '@/components/Logo.vue'
import { useAuthStore } from '@/store/auth'

const router = useRouter()
const authStore = useAuthStore()

const mode = ref<'login' | 'register'>('login')
const username = ref('')
const password = ref('')
const loading = ref(false)
const error = ref('')

async function submit() {
  if (!username.value || !password.value) {
    error.value = '请输入用户名和密码'
    return
  }
  loading.value = true
  error.value = ''
  try {
    if (mode.value === 'login') {
      await authStore.login(username.value, password.value)
    } else {
      await authStore.register(username.value, password.value)
    }
    router.push('/chat')
  } catch (e: any) {
    error.value = e?.response?.data?.detail || '操作失败,请重试'
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <div class="relative flex min-h-full items-center justify-center overflow-hidden bg-ink px-6">
    <div class="pointer-events-none absolute -top-24 left-1/4 h-72 w-72 rounded-full bg-wisdom/30 blur-[100px]" />
    <div class="pointer-events-none absolute bottom-0 right-1/4 h-72 w-72 rounded-full bg-ai-end/25 blur-[100px]" />

    <div class="relative z-10 w-full max-w-sm rounded-3xl bg-paper/95 p-8 shadow-2xl">
      <div class="mb-6 flex justify-center">
        <Logo />
      </div>
      <h1 class="mb-6 text-center text-lg font-semibold text-ink">
        {{ mode === 'login' ? '欢迎回来' : '创建账号' }}
      </h1>

      <div class="space-y-4">
        <input
          v-model="username"
          class="h-14 w-full rounded-2xl border border-ink/10 bg-white px-4 text-sm outline-none transition focus:border-wisdom"
          placeholder="用户名"
        />
        <input
          v-model="password"
          type="password"
          class="h-14 w-full rounded-2xl border border-ink/10 bg-white px-4 text-sm outline-none transition focus:border-wisdom"
          placeholder="密码"
          @keydown.enter="submit"
        />

        <p v-if="error" class="text-center text-xs text-cinnabar">{{ error }}</p>

        <button
          class="h-14 w-full rounded-2xl bg-gradient-to-r from-wisdom to-ai-end text-sm font-medium text-paper transition hover:opacity-90 disabled:opacity-50"
          :disabled="loading"
          @click="submit"
        >
          {{ loading ? '请稍候…' : mode === 'login' ? '登录' : '注册' }}
        </button>
      </div>

      <p class="mt-6 text-center text-xs text-ink/50">
        {{ mode === 'login' ? '还没有账号?' : '已有账号?' }}
        <button class="font-medium text-wisdom" @click="mode = mode === 'login' ? 'register' : 'login'">
          {{ mode === 'login' ? '去注册' : '去登录' }}
        </button>
      </p>
    </div>
  </div>
</template>
