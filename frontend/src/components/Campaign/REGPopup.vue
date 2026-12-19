<script setup>
const props = defineProps({ isOpen: Boolean })
const emit = defineEmits(['close'])


const close = () => {
    emit('close')
}
</script>

<template>
    <div v-if="isOpen" class="popup-backdrop" @click.self="close">
        <div class="popup-box">
            <h2>Random Encounter</h2>
            <slot></slot>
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
}
.code {
  font-family: monospace;
  font-size: 1.25rem;
  letter-spacing: 0.1em;
}
</style>