<script setup lang="ts">
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import Logo from '@/components/Logo.vue'
import Sidebar from '@/components/Sidebar.vue'
import { useAuthStore } from '@/store/auth'

const authStore = useAuthStore()
const router = useRouter()
const username = ref(authStore.user?.username || '')
const currentPassword = ref('')
const password = ref('')
const confirmPassword = ref('')
const showPasswordForm = ref(false)
const avatar = ref(authStore.user?.avatar || '')
const avatarFile = ref<HTMLInputElement | null>(null)
const saving = ref(false)
const feedback = ref('')

async function save() {
  saving.value = true
  feedback.value = ''
  try {
    await authStore.updateProfile({ username: username.value.trim() })
    feedback.value = '资料已更新'
  } catch (error: any) {
    feedback.value = error?.response?.data?.detail || '保存失败，请重试'
  } finally {
    saving.value = false
  }
}

async function changePassword() {
  feedback.value = ''
  if (password.value !== confirmPassword.value) {
    feedback.value = '两次新密码不一致'
    return
  }
  saving.value = true
  try {
    await authStore.updateProfile({ current_password: currentPassword.value, password: password.value })
    password.value = ''
    currentPassword.value = ''
    confirmPassword.value = ''
    showPasswordForm.value = false
    feedback.value = '密码已更新'
  } catch (error: any) {
    feedback.value = error?.response?.data?.detail || '密码修改失败，请重试'
  } finally {
    saving.value = false
  }
}

async function chooseAvatar(event: Event) {
  const file = (event.target as HTMLInputElement).files?.[0]
  if (!file) return
  try {
    await authStore.uploadAvatar(file)
    avatar.value = authStore.user?.avatar || ''
    feedback.value = '头像已更新'
  } catch (error: any) {
    feedback.value = error?.response?.data?.detail || '头像上传失败'
  }
}

function logout() {
  authStore.logout()
  router.push('/login')
}
</script>

<template>
  <div class="flex h-full"><Sidebar /><main class="min-w-0 flex-1 overflow-y-auto px-6 py-8 md:px-10"><div class="mx-auto max-w-2xl">
    <div class="mb-8 flex items-center gap-4"><Logo size="sm" /><h1 class="text-2xl font-semibold text-ink">个人中心</h1></div>
    <section class="rounded-2xl border border-ink/10 bg-white/70 p-6 shadow-sm">
      <div class="flex flex-col items-center text-center">
        <img v-if="avatar" :src="avatar" alt="头像" class="h-[90px] w-[90px] rounded-full object-cover shadow-sm" />
        <div v-else class="flex h-[90px] w-[90px] items-center justify-center rounded-full bg-wisdom text-xl font-semibold text-paper">{{ (authStore.user?.username || 'U').slice(0, 1).toUpperCase() }}</div>
        <p class="mt-3 text-lg font-medium text-ink">{{ authStore.user?.username || '未设置用户名' }}</p>
        <button class="mt-2 text-sm text-wisdom hover:underline" @click="avatarFile?.click()">更换头像</button>
        <input ref="avatarFile" type="file" accept="image/jpeg,image/png,image/webp,image/gif" class="hidden" @change="chooseAvatar" />
      </div>
      <div class="mt-8 grid gap-4">
        <label class="grid gap-1 text-sm text-ink/70">用户名<input v-model="username" class="rounded-xl border border-ink/10 bg-white px-3 py-2.5 outline-none focus:border-wisdom" /></label>
      </div>
      <p v-if="feedback" class="mt-4 text-sm" :class="feedback.includes('失败') ? 'text-cinnabar' : 'text-wisdom'">{{ feedback }}</p>
      <div class="mt-5 divide-y divide-ink/10 overflow-hidden rounded-xl border border-ink/10 bg-white/60"><button class="flex w-full items-center justify-between px-4 py-3 text-left text-sm font-medium text-wisdom transition hover:bg-wisdom/5 disabled:opacity-50" :disabled="saving" @click="save"><span>保存资料</span><span aria-hidden="true">→</span></button><button class="flex w-full items-center justify-between px-4 py-3 text-left text-sm font-medium text-ink transition hover:bg-ink/5" @click="showPasswordForm = !showPasswordForm"><span>修改密码</span><span aria-hidden="true">→</span></button><button class="flex w-full items-center justify-between px-4 py-3 text-left text-sm font-medium text-cinnabar transition hover:bg-cinnabar/5" @click="logout"><span>退出登录</span><span aria-hidden="true">→</span></button></div>
      <div v-if="showPasswordForm" class="mt-5 grid gap-4 rounded-xl border border-ink/10 bg-paper/60 p-4"><label class="grid gap-1 text-sm text-ink/70">旧密码<input v-model="currentPassword" type="password" autocomplete="current-password" class="rounded-xl border border-ink/10 bg-white px-3 py-2.5 outline-none focus:border-wisdom" /></label><label class="grid gap-1 text-sm text-ink/70">新密码<span class="text-xs text-ink/40">至少 8 位，必须包含字母和数字，可包含符号</span><input v-model="password" type="password" autocomplete="new-password" class="rounded-xl border border-ink/10 bg-white px-3 py-2.5 outline-none focus:border-wisdom" /></label><label class="grid gap-1 text-sm text-ink/70">确认新密码<input v-model="confirmPassword" type="password" autocomplete="new-password" class="rounded-xl border border-ink/10 bg-white px-3 py-2.5 outline-none focus:border-wisdom" /></label><button class="w-fit rounded-full bg-wisdom px-5 py-2.5 text-sm font-medium text-paper disabled:opacity-50" :disabled="saving" @click="changePassword">确认修改</button></div>
    </section>
  </div></main></div>
</template>
