<script setup>
import { ref, watch } from 'vue'

const emit = defineEmits(['move-map', 'contextmenu'])

const isDragging = ref(false)

const map = defineModel({
    type: Object,
    default: () => ({})
})

let startX = 0
let startY = 0

function startDrag(e) {
    isDragging.value = true

    startX = e.clientX - map.value.x
    startY = e.clientY - map.value.y

    e.currentTarget.setPointerCapture(e.pointerId)
}

function onDrag(e) {
    if (!isDragging.value) return

    map.value.x = e.clientX - startX
    map.value.y = e.clientY - startY
}

function stopDrag(e) {
    if (!isDragging.value) return
    if (e.type === 'pointerup') {
        emit('move-map', {
            map_id: map.value.map_id,
            width: map.value.width,
            height: map.value.height,
            x: map.value.x,
            y: map.value.y
        })
    }

    isDragging.value = false

    if (e.currentTarget.hasPointerCapture(e.pointerId)) {
        e.currentTarget.releasePointerCapture(e.pointerId)
    }
}

function showContextMenu(e) {
    e.preventDefault()
    emit('contextmenu', e, map.value)
}

</script>

<template>
    <div class="container">
        <div
            class="movable-map"
            @pointerdown="startDrag($event, map)"
            @pointermove="onDrag"
            @pointerup="stopDrag"
            @pointercancel="stopDrag"
            @contextmenu="showContextMenu($event, map)"
        >
            <!-- <img :src="map.file_path" :width="map.width" :height="map.height"/> -->
            <img
                :src="`http://localhost:8000/${map.file_path.replaceAll('\\', '/')}`"
                :width="map.width"
                :height="map.height"
            />
            
            <!-- <p>{{ maps }}</p> -->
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

.movable-map {
    position: absolute;
    pointer-events: auto;
    cursor: grab;
    touch-action: none;
}

.movable-map:active {
    cursor: grabbing;
}

.movable-map img {
    display: block;
    user-select: none;
    -webkit-user-drag: none;
    pointer-events: none;
}
</style>