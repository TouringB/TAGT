<script setup>
import { computed, watch } from 'vue'

defineProps({
    name: {
        type: String,
        required: true
    }
})

const abilityScore = defineModel({ type: Number, default: 10 })

const abilityMod = computed(() => {
    const score = Number(abilityScore.value)
    return Number.isFinite(score) ? Math.floor((score - 10) / 2) : 0
})
</script>

<template>
    <div class="abilities">
        <input 
            type="number" 
            class="ability-score" 
            v-model.number="abilityScore" 
            :min=1 
            :max=30 
            placeholder=10 
            @keydown="['e', 'E', '+', '-', '.'].includes($event.key) && $event.preventDefault()"
            @paste.prevent
            @input="abilityScore = Math.min(30, Math.max(1, Math.trunc(Number($event.target.value) || 1)))" 
        />
        <input type="number" class="ability-modifier" :value="abilityMod" readonly/>
    </div>
</template>

<style scoped>

</style>