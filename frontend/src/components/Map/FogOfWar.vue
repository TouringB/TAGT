<script setup>
import { ref } from 'vue'

const isDrawing = ref(false)


const handleDrawing = () => {
    isDrawing.value = !isDrawing.value;
}

const startDrawing = (event) => {
    event.preventDefault()

    startX = e.clientX - startX
    startY = e.clientY - startY

    event.currentTarget.setPointerCapture(e.pointerId)
}

function onDraw(event) {
    if (!isDrawing.value) return

    // map.value.x = e.clientX - startX
    // map.value.y = e.clientY - startY
}

function stopDrawing(event) {
    if (!isDrawing.value) return

    // if (e.type === 'pointerup') {
    //     emit('fog-of-war', {
    //         map_id: map.value.map_id,
    //         x: map.value.x,
    //         y: map.value.y
    //     })
    // }

    isDrawing.value = false

    if (e.currentTarget.hasPointerCapture(e.pointerId)) {
        e.currentTarget.releasePointerCapture(e.pointerId)
    }
}




defineExpose = ({ handleDrawing })
</script>

<template>

</template>

<style scoped>

</style>