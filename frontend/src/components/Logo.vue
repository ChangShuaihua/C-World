<script setup lang="ts">
defineProps<{ size?: 'sm' | 'md'; tone?: 'light' | 'dark' }>()
</script>

<template>
  <div class="cworld-logo" :class="[size === 'sm' ? 'cworld-logo--sm' : 'cworld-logo--md', tone === 'light' && 'cworld-logo--light']" aria-label="C World">
    <div class="cworld-mark" aria-hidden="true">
      <span class="cworld-c">C</span>
      <span class="cworld-base" />
    </div>
    <span class="cworld-wordmark"><strong>C</strong><span>_</span>World</span>
  </div>
</template>

<style scoped>
.cworld-logo {
  display: inline-flex;
  align-items: center;
  gap: .65rem;
  color: var(--color-ink);
}
.cworld-mark {
  position: relative;
  display: grid;
  place-items: center;
  flex: 0 0 auto;
  overflow: hidden;
  border-radius: 12px;
  color: #f4f1e8;
  background: linear-gradient(140deg, #2557a7 0%, #2557a7 58%, #e5b83f 58%, #e5b83f 100%);
  box-shadow: 0 7px 16px rgba(37, 87, 167, .2);
}
.cworld-mark::after {
  content: '';
  position: absolute;
  inset: 0;
  background: linear-gradient(120deg, transparent 35%, rgba(255,255,255,.2) 50%, transparent 66%);
  transform: translateX(-130%);
  transition: transform .55s ease;
}
.cworld-logo:hover .cworld-mark::after { transform: translateX(130%); }
.cworld-c {
  position: relative;
  z-index: 1;
  margin-left: -.08em;
  font-family: Georgia, serif;
  font-weight: 700;
  line-height: 1;
}
.cworld-base {
  position: absolute;
  z-index: 1;
  bottom: 18%;
  left: 29%;
  width: 42%;
  height: 3px;
  border-radius: 99px;
  background: #f4f1e8;
}
.cworld-wordmark { font-size: 1.2rem; font-weight: 700; letter-spacing: .01em; }
.cworld-wordmark span { color: #e5b83f; font-weight: 500; }
.cworld-logo--sm .cworld-mark { width: 2rem; height: 2rem; border-radius: 9px; }
.cworld-logo--sm .cworld-c { font-size: 1.25rem; }
.cworld-logo--sm .cworld-base { height: 2px; }
.cworld-logo--sm .cworld-wordmark { font-size: 1.05rem; }
.cworld-logo--md .cworld-mark { width: 2.35rem; height: 2.35rem; }
.cworld-logo--md .cworld-c { font-size: 1.5rem; }
.cworld-logo--light { color: #f4f1e8; }
@media (prefers-reduced-motion: reduce) { .cworld-mark::after { transition: none; } }
</style>
