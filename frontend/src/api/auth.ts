import http from './http'

export interface User {
  id: number
  username: string
  avatar?: string
  create_time: string
}

export interface TokenResponse {
  token: string
  user: User
}

export function register(username: string, password: string) {
  return http.post<TokenResponse>('/auth/register', { username, password })
}

export function login(username: string, password: string) {
  return http.post<TokenResponse>('/auth/login', { username, password })
}

export function getMe() {
  return http.get<User>('/auth/me')
}

export function updateProfile(payload: { username?: string; current_password?: string; password?: string; avatar?: string }) {
  return http.patch<User>('/auth/me', payload)
}

export function uploadAvatar(file: File) {
  const form = new FormData()
  form.append('file', file)
  return http.post<User>('/auth/me/avatar', form, { headers: { 'Content-Type': 'multipart/form-data' } })
}
