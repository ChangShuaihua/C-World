<script setup lang="ts">
defineProps<{ size?: 'sm' | 'md' }>()
</script>

<template>
  <div class="flex items-center gap-2.5">
    <div
      class="flex items-center justify-center rounded-xl bg-gradient-to-br from-wisdom to-ai-end text-paper font-bold shadow-sm"
      :class="size === 'sm' ? 'h-8 w-8 text-base' : 'h-9 w-9 text-lg'"
    >
      C
    </div>
    <span
      class="font-bold tracking-wide text-ink"
      :class="size === 'sm' ? 'text-lg' : 'text-xl'"
    >
      C World
    </span>
  </div>
</template>
