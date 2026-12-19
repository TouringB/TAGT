<script setup>
import { hitDice } from '@/data/hitDice'

const combatStats = defineModel({
    type: Object,
    default: () => ({
        armorClass: 10,
        initiative: 0,
        speed: 30,
        hitDie: '1d12'
    })
})
</script>

<template>
    <div>
        <div>
            <p>Armor Class</p>
            <input 
                type="number" 
                step="1" class="battleStat" 
                v-model="combatStats.armorClass" 
                :min="0" 
                :max="35" 
                placeholder="10"
                @keydown="['e', 'E', '+', '-', '.'].includes($event.key) && $event.preventDefault()"
                @paste.prevent
                @input="combatStats.armorClass = Math.min(35, Math.max(0, Math.trunc(Number($event.target.value) || 0)))" 
            />
        </div>
        <div>
            <p>Initiative</p>
            <input 
                type="number" 
                step="1" 
                class="battleStat" 
                v-model="combatStats.initiative" 
                :min="0" 
                :max="50" 
                placeholder="0"
                @keydown="['e', 'E', '+', '-', '.'].includes($event.key) && $event.preventDefault()"
                @paste.prevent
                @input="combatStats.initiative = Math.min(50, Math.max(0, Math.trunc(Number($event.target.value) || 0)))"
            />
        </div>
        <div>
            <p>Speed</p>
            <input 
                type="number" 
                step="1" 
                class="battleStat" 
                v-model="combatStats.speed" 
                :min="5" 
                :max="100" 
                placeholder="30"
                @keydown="['e', 'E', '+', '-', '.'].includes($event.key) && $event.preventDefault()"
                @paste.prevent
                @input="combatStats.speed = Math.min(100, Math.max(0, Math.trunc(Number($event.target.value) || 0)))" 
            />
        </div>
        <div>
            <p>Hit Dice</p>
            <select v-model="combatStats.hitDie">
                <option v-for="die in hitDice" :key="die" :value="die">{{ die }}</option>
            </select>
        </div>
    </div>
</template>

<style scoped>

</style>