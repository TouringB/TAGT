<script setup>
import { ref, computed } from 'vue';
import { useDiceRoller } from '@dice-roller/vue';

const emit = defineEmits(['dice-roll'])
// d2, d4, d6, d8, d10, d12, d20
const dice = ['d2', 'd4', 'd6', 'd8', 'd10', 'd12', 'd20']
const numDice = ref(1)
const currentType = ref('')

const notation = computed(() => 
  currentType.value ? `${numDice.value}${currentType.value}` : '4d6'
)

const inputId = sessionStorage.getItem('session_id');
const { bind, on, roll, output, error, labels, copy } = useDiceRoller({
  notation,
});


const addDie = (type) => {
    if (type === currentType.value) {
        numDice.value = numDice.value + 1
    } else {
        currentType.value = type
        numDice.value = 1;
    }
}

const rollDice = () => {
    console.log("I am lame")
    roll()
    console.log("I am awesome")
    console.log(output.value.total)
    console.log(notation.value)
    emit('dice-roll', notation.value, output.value.total)
}
</script>

<template>
  <div class="dice">
        <button v-for="type in dice" :key="type" @click="addDie(type)">
            {{ type }}
        </button>
        <!-- <p>Num of dice {{ numDice }}</p> -->
        <!-- <label :for="inputId">{{ labels.notation }}</label> -->
        <input
            :id="inputId"
            v-bind="bind"
            v-on="on"
            :aria-invalid="error ? 'true' : undefined"
            :aria-describedby="error ? `${inputId}-error` : undefined"
            :disabled="true"
        />
        <button type="button" :disabled="!bind.value" @click="rollDice">Roll</button>
        <p v-if="error" :id="`${inputId}-error`" role="alert">{{ error }}</p>
        <!-- <output :for="inputId" aria-live="polite">{{ output }}</output> -->
        <span role="status">{{ copy.error || (copy.copied ? labels.copied : '') }}</span>
  </div>
</template>

<style scoped>

.dice {
    display: grid;
    grid-template-columns: repeat(3, 1fr); ;
    justify-content: center;
    align-items: center;
    gap: 5px;
    overflow: auto;
}

.dice button {
    width: 80%;
}

.dice input {
    width: 70%;
}
</style>