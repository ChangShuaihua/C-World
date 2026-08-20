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
