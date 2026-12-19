import { onUnmounted } from 'vue'

export function useBannerTimer() {
  let timeoutId = null

  const startBannerTimer = (bannerStateRef, delay = 10000) => {
    clearTimeout(timeoutId)
    timeoutId = setTimeout(() => {
      bannerStateRef.value = false
    }, delay)
  }

  onUnmounted(() => clearTimeout(timeoutId))

  return { startBannerTimer }
}