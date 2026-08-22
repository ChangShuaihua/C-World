<script setup lang="ts">
import { onMounted } from 'vue'
import { useAuthStore } from '@/store/auth'

const authStore = useAuthStore()
onMounted(() => authStore.restoreSession())
</script>

<template>
  <router-view />
</template>
