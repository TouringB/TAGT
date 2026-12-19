<!-- <script setup>
import { ref } from 'vue'

const emit = defineEmits(['move-map', 'contextmenu'])

const isDragging = ref(null)

const maps = defineModel({
    type: Object,
    default: () => ({})
})

let startX = 0
let startY = 0

function startDrag(e, map) {
    isDragging.value = map.map_id

    startX = e.clientX - map.x
    startY = e.clientY - map.y

    e.currentTarget.setPointerCapture(e.pointerId)
}

function onDrag(e) {
    if (isDragging.value === null) return

    const currentMap = maps.value[isDragging.value]
    if (!currentMap) return

    currentMap.x = e.clientX - startX
    currentMap.y = e.clientY - startY
}

function stopDrag(e) {
    if (isDragging.value === null) return

    const mapId = isDragging.value
    const currentMap = maps.value[mapId]

    if (currentMap && e.type === 'pointerup') {
        emit('move-map', {
            map_id: mapId,
            width: currentMap.width,
            height: currentMap.height,
            x: currentMap.x,
            y: currentMap.y
        })
    }

    isDragging.value = null

    if (e.currentTarget.hasPointerCapture(e.pointerId)) {
        e.currentTarget.releasePointerCapture(e.pointerId)
    }
}

function showContextMenu(e, map) {
    e.preventDefault()
    emit('contextmenu', e, map)
}
</script>

<template>
    <div class="container">
        <div
            v-for="map in maps"
            :key="map.map_id"
            class="movable-map"
            :style="{
                transform: `translate(${map.x}px, ${map.y}px)`
            }"
            @pointerdown="startDrag($event, map)"
            @pointermove="onDrag"
            @pointerup="stopDrag"
            @pointercancel="stopDrag"
            @contextmenu="showContextMenu($event, map)"
        ></div>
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

.movable-circle:active {
    cursor: grabbing;
}
</style> -->