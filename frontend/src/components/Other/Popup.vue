<script setup>
// Accepts from parent
defineProps({ isOpen: Boolean })
// Sends to parent
const emit = defineEmits(['close'])

const close = () => {
  emit('close')
}
</script>

<template>
  <div v-if="isOpen" class="popup-backdrop" @click.self="close">
    <div class="popup-box">
      <!-- <h2 class="center">Campaign Manager</h2> -->
      <slot></slot>
      <button @click="close">Cancel</button>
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
}
.popup-box {
  background: #834913;
  padding: 2rem;
  border-radius: 8px;
  text-align: center;
}
</style>