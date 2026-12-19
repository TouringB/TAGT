<script setup>
import { classes } from '@/data/classes'
import { races } from '@/data/races'
import { alignment } from '@/data/alignment';

const character = defineModel({ type: Object, required: true })

</script>

<template>
    <div class="character-sheet">
        <div class="container">
            <div class="row">
                <div class="">
                    <p>Character Name</p>
                    <input type="text" class="form-control" v-model="character.name" placeholder="Name" minlength="3" maxlength="20">
                </div>
                <div class="row">
                    <div class="">
                        <p>Class</p>
                        <!-- <input type="text" class="form-control" v-model="character.character_class" placeholder="Class"> -->
                         <select v-model="character.character_class" class="form-control">
                            <option v-for="c in classes" :key="c" :value="c">{{ c }}</option>
                         </select>
                    </div>
                    <div class="">
                        <p>Level</p>
                        <input 
                            type="number" 
                            class="form-control" 
                            v-model="character.level"
                            placeholder="1" 
                            :min="1" 
                            :max="20"
                            @keydown="['e', 'E', '+', '-', '.'].includes($event.key) && $event.preventDefault()"
                            @paste.prevent
                            @input="character.level = Math.min(20, Math.max(1, Math.trunc(Number($event.target.value) || 1)))" 
                        >
                    </div>
                    <div class="">
                        <p>Background</p>
                        <input 
                            type="text" 
                            class="form-control" 
                            v-model="character.sheet_data.background" 
                            placeholder="Background" 
                            :minlength="3" 
                            :maxlength="20"
                        >
                    </div>
                    <!-- <div class="">
                        Player Name
                        <input type="text" class="form-control" v-model="username" placeholder="Username">
                    </div> -->
                </div>
                <div class="row">
                    <div class="">
                        <p>Race</p>
                        <!-- <input type="text" class="form-control" v-model="character.sheet_data.race" placeholder="Race"> -->
                        <select class="form-control" v-model="character.sheet_data.race">
                            <option v-for="race in races" :key="race" :value="race">{{ race }}</option>
                        </select>
                    </div>
                    <div class="">
                        <p>Alignment</p>
                        <select class="form-control" v-model="character.sheet_data.alignment">
                            <option v-for="align in alignment" :key="align" :value="align">{{ align }}</option>
                        </select>
                    </div>
                </div>
            </div>
        </div>
    </div>
</template>

<style scoped>
.character-sheet {
    display: flex;
    flex-direction: column;
    justify-content: flex-start;
    align-items: stretch;
    margin-top: 0;
    padding-top: 0;
    height: 100%;
}

.character-sheet select, input {
    width: 17vw;
}

.character-sheet p {
    margin-bottom: 0;
}
</style>