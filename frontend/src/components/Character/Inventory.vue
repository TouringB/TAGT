<script setup>
import { ref } from 'vue'

const item = ref()

const inventory = defineModel({
    type: Array,
    default: () => []
})

function addItem() {
    if (!item.value.trim()) return

    inventory.value.push(item.value.trim())
    item.value = ''
}

function removeItem(item) {
    inventory.value.pop(item)
}
</script>

<template>
    <p>Inventory</p>
    <input
        type="text"
        class="inventory-text"
        :maxlength="20"
        v-model="item"
        @keyup.enter="addItem"
    />
    <button @click="addItem">Add</button>

    <div v-for="(entry, index) in inventory" :key="index">
        {{ entry }}
        <button @click="removeItem(entry)">Remove</button>
    </div>
</template>

<style scoped>
</style>