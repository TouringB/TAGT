<script setup>
import CharacterOverview from './CharacterOverview.vue';
import AbilityScore from './AbilityScore.vue';
import SkillsAndSaves from './SkillsAndSaves.vue';
import CombatStats from './CombatStats.vue';
import FeaturesAndNotes from './FeaturesAndNotes.vue';
import Inventory from './Inventory.vue';
import Spells from './Spells.vue';
import { attributes } from './../../data/attributes.js'

const character = defineModel({ type: Object, required: true })
defineProps({
    pageNum: {
        type: Number,
        required: true
    }
})

</script>

<template>
    <div class="character-container">
        <CharacterOverview v-if="pageNum == 0" v-model="character" />
        <h1 v-if="pageNum == 1">Attributes</h1>
        <div v-if="pageNum == 1" v-for="attr in attributes" :key="attr">
            {{ attr }}
            <AbilityScore :name="attr" v-model="character.sheet_data.abilities[attr]" />
        </div>
        <h1 v-if="pageNum == 2">Saves</h1>
        <div v-if="pageNum == 2" v-for="attr in attributes" :key="attr">
            {{ attr }}
            <SkillsAndSaves
                v-model:skillsAndSaves="character.skillsAndSaves" />
        </div>
        <CombatStats v-if="pageNum == 3" v-model="character.sheet_data.combat_stats" />
        <!-- <FeaturesAndNotes v-if="pageNum == 4" v-model="character.sheet_data.features_and_notes" /> -->
        <Inventory v-if="pageNum == 4" v-model="character.sheet_data.inventory" />
        <Spells v-if="pageNum == 5" v-model="character.sheet_data.spells" />
    </div>
</template>

<style scoped>
.character-container {
    width: 30vW;
    height: 50vh;
}
</style>