<script setup>
import { ref, watch } from 'vue'

const props = defineProps({ isOpen: Boolean })
const emit = defineEmits(['close'])
const inviteCode = ref(sessionStorage.getItem('inviteCode'));
const isCopied = ref(false)

// Gets invite code, and sets isCopied to false
watch (() => props.isOpen, (open) => {
    if (open) {
        inviteCode.value = sessionStorage.getItem('inviteCode')
        isCopied.value = false;
    }
})

const close = () => {
  emit('close')
}

// Does not work, supposed to copy the text to computer
const copyToClipboard = async () => { // found on google searches
  try {
    await navigator.clipboard.writeText(codeSnippet.value)
    
    // Toggle state to show a temporary success indicator
    isCopied.value = true
    setTimeout(() => {
      isCopied.value = false
    }, 2000)
  } catch (error) {
    console.error("Failed to copy text: ", error)
  }
}
</script>

<template>
    <div v-if="isOpen" class="popup-backdrop" @click.self="close">
        <div class="popup-box">
            <h2>Invite Players</h2>
            <p v-if="inviteCode" class="code">{{ inviteCode }}</p>
            <p v-else>No invite code available.</p>
            <button class="copy-btn" :disabled="!inviteCode" @click="copyToClipboard">
                {{ isCopied ? '✓ Copied!' : 'Copy Code' }}
            </button>
            <button @click="close">Close</button>
        </div>
    </div>
</template>

<style scoped>
.popup-backdrop {
  position: fixed;
  top: 0; left: 0; width: 100%; height: 100%;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  justify-content: center;
  align-items: center;
  z-index: 5;
}
.popup-box {
  background: #834913;
  padding: 2rem;
  border-radius: 8px;
  text-align: center;
  border: #1e1a47 solid;
}
.code {
  font-family: monospace;
  font-size: 1.25rem;
  letter-spacing: 0.1em;
}
</style>