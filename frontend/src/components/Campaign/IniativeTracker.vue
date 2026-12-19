<script setup>
import { ref } from 'vue'

const isDisplayed = ref(true);


function handleDisplay() {
    isDisplayed.value = !isDisplayed.value
}
</script>

<template>
    <div class="container">
        <button @click="handleDisplay">Toggle Iniative</button>
        <div v-show="isDisplayed">
            <slot></slot>
        </div>
    </div>
</template>

<style scoped>
.container {
    position: absolute;
    /* top: 1rem; */
    /* left: 12.7vw; */
    display: flex;
    flex-direction: column;
    gap: 0.5rem;
    padding: 0.75rem;
    background-color: #834913;
    border: 2px solid #1e1a47;
    border-radius: 6px;
    min-width: 12rem;
    max-height: 70vh;
    overflow-y: auto;
    z-index: 800;
}

.container :deep(p),
.container :deep(.initiative-row) {
    font-size: 15px;
    margin: 0;
}
</style>