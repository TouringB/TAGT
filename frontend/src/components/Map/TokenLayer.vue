<script setup>
import { ref } from 'vue'

const emit = defineEmits(['move-token', 'contextmenu'])
const userRole = sessionStorage.getItem('role')

const isDragging = ref(null)

const tokens = defineModel({
    type: Object,
    default: () => ({})
})

let startX = 0
let startY = 0

function startDrag(e, token) {
    isDragging.value = token.token_id

    startX = e.clientX - token.x
    startY = e.clientY - token.y

    e.currentTarget.setPointerCapture(e.pointerId)
}

function onDrag(e) {
    if (isDragging.value === null) return

    const currentToken = tokens.value[isDragging.value]
    if (!currentToken) return

    currentToken.x = e.clientX - startX
    currentToken.y = e.clientY - startY
}

function stopDrag(e) {
    if (isDragging.value === null) return

    const tokenId = isDragging.value
    const currentToken = tokens.value[tokenId]

    if (currentToken && e.type === 'pointerup') {
        emit('move-token', {
            token_id: tokenId,
            x: currentToken.x,
            y: currentToken.y,
            visible: currentToken.visible
        })
    }

    isDragging.value = null

    if (e.currentTarget.hasPointerCapture(e.pointerId)) {
        e.currentTarget.releasePointerCapture(e.pointerId)
    }
}

function showContextMenu(e, token) {
    e.preventDefault()
    emit('contextmenu', e, token)
}
</script>

<template>
    <div class="container">
        <div
            v-for="token in tokens"
            v-show="userRole == 'DUNGEON MASTER' || token.visible"
            :key="token.token_id"
            class="movable-circle"
            :class="{
                'dm-hidden': userRole == 'DUNGEON MASTER' && !token.visible
            }"
            :style="{
                transform: `translate(${token.x}px, ${token.y}px)`,
                backgroundColor: token.color || 'green'
            }"
            @pointerdown="startDrag($event, token)"
            @pointermove="onDrag"
            @pointerup="stopDrag"
            @pointercancel="stopDrag"
            @contextmenu="showContextMenu($event, token)"
        >
            <div class="token-banner">
                <p>Name: {{ token.character_name || token.monster_name }}</p>
                <p v-show="userRole == 'DUNGEON MASTER' || token.character_name">Current HP: {{ token.current_hp }}</p>
            </div>
        </div>
    </div>
</template>

<style scoped>
.container {
    position: absolute;
    inset: 0;
    width: 100%;
    height: 100%;
    overflow: hidden;
    pointer-events: none;
}

.movable-circle {
    width: 40px;
    height: 40px;
    background-color: #3498db;
    border-radius: 50%;
    position: absolute;
    cursor: grab;
    touch-action: none;
    pointer-events: auto;
}

.dm-hidden {
    opacity: 50%;
}

.movable-circle:active {
    cursor: grabbing;
}

.token-banner {
    position: relative;
    display: flex;
    gap: 20px;
    bottom: 35px;
    justify-content: center;
    color: black;
    white-space: nowrap;
    opacity: 0;
    transition: opacity 0.2s ease-in-out
}

.movable-circle:hover .token-banner:hover {
    opacity: 1;
}
</style>