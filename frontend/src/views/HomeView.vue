<script setup lang="ts">
import { useRouter } from 'vue-router'

import Logo from '@/components/Logo.vue'

const router = useRouter()

function enter() {
  const token = localStorage.getItem('cworld_token')
  router.push(token ? '/chat' : '/login')
}
</script>

<template>
  <div class="relative flex min-h-full flex-col overflow-hidden bg-ink text-paper">
    <!-- AI 光效 -->
    <div class="pointer-events-none absolute -top-32 left-1/2 h-96 w-[42rem] -translate-x-1/2 rounded-full bg-ai-start/30 blur-[120px]" />
    <div class="pointer-events-none absolute bottom-0 right-0 h-80 w-96 rounded-full bg-ai-end/20 blur-[120px]" />

    <header class="relative z-10 mx-auto flex w-full max-w-6xl items-center justify-between px-6 py-6">
      <Logo />
      <button class="rounded-xl border border-paper/20 px-4 py-2 text-sm text-paper/80 transition hover:bg-paper/10" @click="enter">
        登录
      </button>
    </header>

    <main class="relative z-10 flex flex-1 flex-col items-center justify-center px-6 text-center">
      <h1 class="mb-4 bg-gradient-to-r from-paper via-paper to-ai-end bg-clip-text text-6xl font-bold tracking-tight text-transparent md:text-7xl">
        C World
      </h1>
      <p class="mb-2 text-xl text-paper/80">AI,让世界更懂你</p>
      <p class="mb-10 text-sm text-paper/50">连接 · 认知 · 创造 —— 下一代智能知识空间</p>
      <button
        class="rounded-2xl bg-gradient-to-r from-wisdom to-ai-end px-10 py-3.5 text-lg font-medium text-paper shadow-xl shadow-ai-end/30 transition hover:opacity-90"
        @click="enter"
      >
        开启 C World
      </button>
    </main>

    <footer class="relative z-10 py-6 text-center text-xs text-paper/30">
      C World · 让每个人拥有属于自己的 AI 世界
    </footer>
  </div>
</template>
