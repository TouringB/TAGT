<script setup>
import { ref } from 'vue'

const item = ref()

const spells = defineModel({
    type: Array,
    default: () => []
})

function addItem() {
    if (!item.value.trim()) return

    spells.value.push(item.value.trim())
    item.value = ''
}

function removeItem(item) {
    spells.value.pop(item)
}
</script>

<template>
    <p>Spells</p>
    <input
        type="text"
        class="spells-text"
        v-model="item"
        @keyup.enter="addItem"
    />
    <button @click="addItem">Add</button>

    <div v-for="(entry, index) in spells" :key="index">
        {{ entry }}
        <button @click="removeItem">Remove</button>
    </div>
</template>

<style scoped>

</style>