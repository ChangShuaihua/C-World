<script setup lang="ts">
import { useRouter } from 'vue-router'
import Logo from '@/components/Logo.vue'

const router = useRouter()
function enter() { router.push(localStorage.getItem('cworld_token') ? '/chat' : '/login') }
</script>

<template>
  <div class="home-shell relative flex min-h-full flex-col overflow-hidden bg-ink text-paper">
    <div class="home-grid pointer-events-none absolute inset-0 opacity-20" style="background-image: linear-gradient(rgba(244,241,232,.07) 1px, transparent 1px), linear-gradient(90deg, rgba(244,241,232,.07) 1px, transparent 1px); background-size: 44px 44px;" />
    <div class="home-glow pointer-events-none absolute -right-24 top-16 h-72 w-72 rounded-full bg-ai-end/20 blur-[100px]" />
    <header class="home-enter relative z-10 mx-auto flex w-full max-w-6xl items-center justify-between px-6 py-6 md:px-10">
      <Logo tone="light" />
      <button class="rounded-full border border-paper/25 px-5 py-2 text-sm text-paper/80 transition hover:border-ai-end hover:text-paper" @click="enter">进入工作台</button>
    </header>
    <main class="relative z-10 mx-auto flex w-full max-w-6xl flex-1 items-center px-6 py-14 md:px-10 md:py-20">
      <div class="max-w-3xl text-left">
        <div class="home-enter home-enter-1 mb-7 flex items-center gap-3 text-xs font-semibold uppercase tracking-[.22em] text-ai-end"><span class="h-px w-10 bg-ai-end" /> PRIVATE INTELLIGENCE DESK</div>
        <h1 class="home-enter home-enter-2 mb-6 max-w-2xl text-5xl font-semibold leading-[1.05] tracking-[-.04em] text-paper sm:text-6xl md:text-8xl">让知识，<br /><span class="text-ai-end">开始工作。</span></h1>
        <p class="home-enter home-enter-3 mb-10 max-w-xl text-base leading-8 text-paper/65 md:text-lg">C World 把对话、文档与思考放在同一张工作台上。连接你的资料，快速找到答案，也留下每一次重要的判断。</p>
        <div class="home-enter home-enter-4 flex flex-col gap-4 sm:flex-row sm:items-center"><button class="group ai-gradient rounded-full px-7 py-3.5 text-sm font-semibold text-paper shadow-lg shadow-ai-start/20 transition hover:-translate-y-0.5 hover:shadow-xl" @click="enter">开始一次对话 <span class="ml-2 inline-block transition-transform group-hover:translate-x-1">→</span></button><span class="text-xs text-paper/40">支持流式问答 · 私有知识库 · Markdown</span></div>
      </div>
      <div class="ml-auto hidden w-64 shrink-0 border-l border-paper/20 pl-6 text-sm text-paper/55 md:block lg:w-80"><p class="mb-8 text-xs uppercase tracking-[.18em] text-paper/35">Today / 01</p><p class="mb-4 text-3xl font-light text-paper">Ask better<br />questions.</p><div class="h-px w-full bg-paper/15" /><p class="mt-4 leading-6">从一个问题开始，把散落的信息变成下一步行动。</p></div>
    </main>
    <footer class="relative z-10 flex items-center justify-between px-6 py-6 text-xs text-paper/35 md:px-10"><span>C WORLD /2026</span><span>CONNECT · COGNITION · CREATE</span></footer>
  </div>
</template>

<style scoped>
.home-enter { animation: rise-in .75s cubic-bezier(.22, 1, .36, 1) both; }
.home-enter-1 { animation-delay: .1s; }
.home-enter-2 { animation-delay: .2s; }
.home-enter-3 { animation-delay: .32s; }
.home-enter-4 { animation-delay: .44s; }
.home-grid { animation: drift 22s linear infinite; }
.home-glow { animation: breathe 5s ease-in-out infinite; }
@keyframes rise-in { from { opacity: 0; transform: translateY(18px); } to { opacity: 1; transform: translateY(0); } }
@keyframes drift { from { transform: translate3d(0, 0, 0); } to { transform: translate3d(44px, 44px, 0); } }
@keyframes breathe { 0%, 100% { opacity: .55; transform: scale(1); } 50% { opacity: .9; transform: scale(1.08); } }
@media (prefers-reduced-motion: reduce) {
  .home-enter, .home-grid, .home-glow { animation: none; }
}
</style>
