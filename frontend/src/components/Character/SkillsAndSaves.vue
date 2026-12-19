<script setup>
import { ref, watch } from 'vue'

const isChecked = ref(false);
const proficiency = defineModel('proficiency', {type: Number, default: 0})
const skillsAndSaves = defineModel('skillsAndSaves', { type: Object, default: () => ({}) })

watch(proficiency, (newVal) => {
    if (typeof newVal !== 'number' || Number.isNaN(newVal)) return
    if (newVal > 6) proficiency.value = 6
    if (newVal < 0) proficiency.value = 0
})
</script>

<template>
    <div>
        <input type="checkbox" v-model="isChecked" />
    </div>
</template>

<style scoped>

</style>