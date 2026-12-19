import { ref } from 'vue'

export const displayName = ref(sessionStorage.getItem('username' || ''))

export function isTokenExpired(token) {
    if (!token) {
        return true
    }

    const payload = JSON.parse(
        atob(token.split(".")[1])
    )

    return payload.exp * 1000 < Date.now()
}

export const isLoggedIn = ref(sessionStorage.getItem('logged-in') === 'true')

export function login() {
    sessionStorage.setItem('logged-in', 'true')
    displayName.value = sessionStorage.getItem('username') || ''
    isLoggedIn.value = true
}

export function logout() {
    sessionStorage.clear()
    isLoggedIn.value = false
}