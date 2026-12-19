<script setup>
import { ref, onMounted, toRaw } from 'vue'
import { useRouter } from 'vue-router'
import axios from 'axios'
import { isTokenExpired } from '@/services/auth'
import CharacterSheetPanel from '@/components/Character/CharacterSheetPanel.vue'; // make this a popup to edit
import Popup from '@/components/Other/Popup.vue'
// import Dice from '@/components/Chat/Dice.vue';

const router = useRouter()

const username = ref('');
const token = ref('');
const characters = ref([]);
const isPopupOpen = ref(false);
const isCharacterPopup = ref(false);
const isLoading = ref(false);
const isEditing = ref(false)

const selectedCharacter = ref({
    character_id: null,
    name: '',
    character_class: '',
    level: 1,
    max_hp: 12,
    current_hp: 12,
    sheet_data: {
        abilities: {
            strength: 10,
            dexterity: 10,
            constituition: 10,
            intelligence: 10,
            wisdom: 10,
            charisma: 10
        },
        skills_and_saves: {},
        combat_stats: {
            hitDie: '1d12'
        },
        features_and_notes: {},
        inventory: [],
        spells: []
    }
})
const characterCopy = ref(null)


// Sends user's token to get their characters to display so they can edit them
const getCharacters = async() => {
    if (isLoading.value) {
        return
    }

    isLoading.value = true
    try {
        const response = await axios.get("http://localhost:8000/characters",
            { headers: {Authorization: `Bearer ${token.value}`}}
        )

        characters.value = response.data
    } catch (error) {
        console.error("Failed to get characters", error)
    } finally {
        isLoading.value = false;
    }
}


const createCharacter = async () => {
    if (isLoading.value || token.value === '') {
        return
    }

    isLoading.value = true;

    try {
        const response = await axios.post("http://localhost:8000/create-character",
            selectedCharacter.value,
            { headers: {Authorization: `Bearer ${token.value}`}}
        )

        console.log("Character being submitted:", selectedCharacter.value);
        console.log("Character JSON:", JSON.stringify(selectedCharacter.value, null, 2));

        isPopupOpen.value = false
        resetSelectedCharacter()

    } catch (error) {
        console.error("Failed to get characters", error)
    } finally {
        isLoading.value = false;
        pageNum.value = 0;
        await getCharacters()
    }

}

const deleteCharacter = async (character) => {
    if (isLoading.value || token.value === '') {
        return;
    }

    isLoading.value = true;

    try {
        await axios.post("http://localhost:8000/delete-character",
            { character_id: character.character_id },
            { headers: {Authorization: `Bearer ${token.value}`}}
        )
        isCharacterPopup.value = false

        resetSelectedCharacter()

    } catch (error) {
        console.error("Failed to get characters", error)
    } finally {
        isLoading.value = false;
        await getCharacters()
    }

}

const editCharacter = async () =>  {
    if (isLoading.value || token.value === '' || isEditing.value === false) {
        return;
    }

    isLoading.value = true;
    // console.log("HERE IS SOMETHING", selectedCharacter.value.character_id)

    try {
        await axios.post(`http://localhost:8000/update-character/${selectedCharacter.value.character_id}`,
            selectedCharacter.value,
            { headers: {Authorization: `Bearer ${token.value}`}}
        )
        // isCharacterPopup.value = false
        // resetSelectedCharacter()

        await getCharacters()
        cancelCharacterEdit()
    } catch (error) {
        console.error("Failed to get characters", error)
    } finally {
        isLoading.value = false
        isCharacterPopup.value = false
        isPopupOpen.value = false
        isEditing.value = false
        pageNum.value = 0
    }
}

function handleOpenCharacter(character) {
    characterCopy.value = character
    selectedCharacter.value = structuredClone(toRaw(character))

    // selectedCharacter.value = character;
    // characterCopy.value = structuredClone(character)
    isCharacterPopup.value = true;
}

function handleEditCharacter() {
    isCharacterPopup.value = false;
    isPopupOpen.value = true;
    isEditing.value = true;
}

function handleAddCharacter() {
    resetSelectedCharacter()
    isPopupOpen.value = true
}

function resetSelectedCharacter() {
    selectedCharacter.value = {
        character_id: null,
        name: '',
        character_class: '',
        level: 1,
        max_hp: 12,
        current_hp: 12,
        sheet_data: {
            abilities: {
                strength: 10,
                dexterity: 10,
                constituition: 10,
                intelligence: 10,
                wisdom: 10,
                charisma: 10
            },
            skills_and_saves: {},
            combat_stats: {
                hitDie: '1d12'
            },
            features_and_notes: {},
            inventory: [],
            spells: []
        }
    }
}

function cancelCharacterEdit() {
    selectedCharacter.value = null
    characterCopy.value = null
    isPopupOpen.value = false
    isCharacterPopup.value = false
    isEditing.value = false
    pageNum.value = 0
    resetSelectedCharacter()
}

onMounted(() => {
    token.value = sessionStorage.getItem('token');
    if (!token.value || isTokenExpired(token.value)) {
        sessionStorage.clear()
        router.push('/login')
    }
    username.value = sessionStorage.getItem('username');
    getCharacters()
});

const pageNum = ref(0);

function nextPage() {
    pageNum.value += 1;
}

function prevPage() {
    pageNum.value -= 1;
}

</script>

<template>
    <div character-dashboard>
        <div class="dashboard-header">
            <h1>Character Dashboard</h1>
            <p>Welcome, {{ username }}</p>
        </div>
        <div class="character-content">
            <button class="campaign-box" @click="handleAddCharacter">+</button>
            <button class="campaign-box" v-for="character in characters" :key="character.character_id" @click="handleOpenCharacter(character)">
                <p>Name: {{ character.name }}</p>
                <p>Class: {{ character.character_class }}</p>
                <p>Level: {{ character.level }}</p>
            </button>
        </div>
        <div class="popup">
            <Popup :is-open="isCharacterPopup" @close="isCharacterPopup = false">
                <h1>Character Manager</h1>
                <ul>
                    <li>
                        <p>{{ selectedCharacter.name }}</p>
                    </li>
                    <li>
                        <p>{{ selectedCharacter.character_class }}</p>
                    </li>
                    <li>
                        <button @click="handleEditCharacter()">Edit</button>
                        <button @click="deleteCharacter(selectedCharacter)">Delete</button>
                    </li>
                </ul>
            </Popup>
            <Popup :is-open="isPopupOpen" @close="cancelCharacterEdit">
                <CharacterSheetPanel :pageNum="pageNum" v-model="selectedCharacter"/>
                <button v-if="pageNum == 5" @click="isEditing ? editCharacter() : createCharacter()">{{isEditing ? 'Edit' : 'Add'}}</button>
                <button :disabled="pageNum == 0" @click="prevPage">Previous</button>
                <button :disabled="pageNum == 5 || selectedCharacter.name == '' 
                    || selectedCharacter.character_class == '' || selectedCharacter.sheet_data['race'] == null 
                    || selectedCharacter.sheet_data['alignment'] == null" 
                @click="nextPage">Next</button>
            </Popup>
        </div>
    </div>
</template>

<style scoped>
.character-dashboard {
    position: relative;
    height: calc(100vh - 91px);
    box-sizing: border-box;
}

.character-content {
    display: flex;
    height: 60%;
    width: 90%;
    margin: 5% auto;
    border: 1px solid #1e1a47;
    gap: 20px;
    border-radius: 8px;
    overflow-x: auto;
    overflow-y: hidden;
    background-color: #834913;
}

.character-content > * {
    flex-shrink: 0;
}

.dashboard-content p {
    font-size: 20px;
}

button.campaign-box {
    /* z-index: 1; */
    cursor: pointer;
    font-size: 2.5rem;
}

button.campaign-box:hover,
button.campaign-box:focus-visible {
    color: #eeeeee;
    border-color: #1e1a47;
    outline: none;
}

.campaign-box {
    display: flex;
    flex-direction: column;
    margin: 20px;
    gap: 10px;
    width: 20%;
    padding: 20px;
    border: 1px solid #1e1a47 ;
    border-radius: 8px;
    justify-content: center;
    align-items: center;
}

.dashboard-header {
    position: relative;
    padding: 8px 12px;
    border-radius: 6px;
}

.dashboard-header h1, .dashboard-header p {
    margin: 0;
}
</style>