<script setup>
import { ref, onMounted, toRaw } from 'vue'
import { useRouter } from 'vue-router'
import axios from 'axios'
import { isTokenExpired } from '@/services/auth'
import CharacterSheetPanel from '@/components/Character/CharacterSheetPanel.vue'; // make this a popup to edit
import Popup from '@/components/Other/Popup.vue'
// import Dice from '@/components/Chat/Dice.vue';

const router = useRouter()

const username = ref('')
const token = ref('')
const npcs = ref([])
const campaignID = ref(null)

const isPopupOpen = ref(false)
const isCharacterPopup = ref(false)
const isLoading = ref(false)
const isEditing = ref(false)
const isCampaignSelection = ref(false)

const ownedCampaigns = ref([])
const selectedNPC = ref({
    non_playable_character_id: null,
    campaign_id: null,
    name: '',
    npc_class: '',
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
const npcCopy = ref(null)


// Sends user's token to get their characters to display so they can edit them
const getNPCS = async() => {
    if (isLoading.value) {
        return
    }

    isLoading.value = true
    try {
        const response = await axios.get("http://localhost:8000/npcs",
            { headers: {Authorization: `Bearer ${token.value}`}}
        )

        npcs.value = response.data
    } catch (error) {
        console.error("Failed to get characters", error)
    } finally {
        isLoading.value = false;
    }
}


const createNPC = async () => {
    if (isLoading.value || token.value === '') return;
    isLoading.value = true;

    try {
        await axios.post("http://localhost:8000/create-npc",
            selectedNPC.value,
            { headers: { Authorization: `Bearer ${token.value}` } }
        );
        isPopupOpen.value = false;
        resetSelectedCharacter();
        pageNum.value = 0;
        isLoading.value = false; // Clear flag before calling getNPCS
        await getNPCS();
    } catch (error) {
        console.error("Failed to create npc", error);
    } finally {
        isLoading.value = false;
    }
}

const deleteCharacter = async (character) => {
    if (isLoading.value || token.value === '') {
        return;
    }

    isLoading.value = true;

    try {
        await axios.post("http://localhost:8000/delete-npc",
            { non_playable_character_id: character.non_playable_character_id },
            { headers: {Authorization: `Bearer ${token.value}`}}
        )
        isCharacterPopup.value = false

        resetSelectedCharacter()

    } catch (error) {
        console.error("Failed to get npcs", error)
    } finally {
        isLoading.value = false;
        await getNPCS()
    }

}

const editNPC = async () =>  {
    if (isLoading.value || token.value === '' || isEditing.value === false) {
        return;
    }

    isLoading.value = true;
    console.log(selectedNPC.value)
    console.log("HERE IS SOMETHING", selectedNPC.value.non_playable_character_id)

    try {
        await axios.post(`http://localhost:8000/update-npc/${selectedNPC.value.non_playable_character_id}`,
            selectedNPC.value,
            { headers: {Authorization: `Bearer ${token.value}`}}
        )

        getNPCS()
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
    npcCopy.value = character
    selectedNPC.value = structuredClone(toRaw(character))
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
    selectedNPC.value = {
        character_id: null,
        campaign_id: null,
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
    selectedNPC.value = null
    npcCopy.value = null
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
    getNPCS()
});

const pageNum = ref(0);

function nextPage() {
    pageNum.value += 1;
    if (pageNum.value === 5) {
        getCampaigns()
        isCampaignSelection.value = true

    }
}

function prevPage() {
    pageNum.value -= 1;
}

const getCampaigns = async () => {
    isLoading.value = true;

    // Checks to see if the user is still logged in
    if (!token.value || isTokenExpired(token.value)) {
        sessionStorage.clear()
        router.push('/login')
        return
    }
    try {
        const response = await axios.get("http://localhost:8000/campaign-dashboard/", {
            headers: { Authorization: `Bearer ${token.value}` }
        });
        console.log(response.data)
        ownedCampaigns.value = response.data.owned_campaigns
    } catch (error) {
        console.error("Error getting campaign information", error)
    } finally {
        isLoading.value = false
    }
}

function handleCampaign(item) {
    console.log(item.campaign_id)
    selectedNPC.value.campaign_id = item.campaign_id
    console.log(selectedNPC.value.campaign_id)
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
            <button class="campaign-box" v-for="character in npcs" :key="character.non_playable_character_id" @click="handleOpenCharacter(character)">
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
                        <p>{{ selectedNPC.name }}</p>
                    </li>
                    <li>
                        <p>{{ selectedNPC.character_class }}</p>
                    </li>
                    <li>
                        <button @click="handleEditCharacter()">Edit</button>
                        <button @click="deleteCharacter(selectedNPC)">Delete</button>
                    </li>
                </ul>
            </Popup>
            <Popup :is-open="isPopupOpen" @close="cancelCharacterEdit">
                <CharacterSheetPanel v-if="pageNum < 6" :pageNum="pageNum" v-model="selectedNPC"/>

                <div v-if="pageNum == 6" class="campaign-selection">
                    <h3>Select a Campaign</h3>
                    <p v-if="ownedCampaigns.length === 0">No campaigns available.</p>
                    <div class="campaign-list">
                        <button
                            type="button"
                            v-for="item in ownedCampaigns"
                            :key="item.campaign_id"
                            class="campaign-option"
                            :class="{ selected: selectedNPC.campaign_id === item.campaign_id }"
                            @click="handleCampaign(item)"
                        >
                            {{ item.title }}
                        </button>
                    </div>
                </div>

                <div class="popup-actions">
                    <button :disabled="pageNum == 0" @click="prevPage">Previous</button>
                    <button
                        v-if="pageNum < 6"
                        :disabled="selectedNPC.name == ''
                            || selectedNPC.character_class == ''
                            || selectedNPC.sheet_data['race'] == null
                            || selectedNPC.sheet_data['alignment'] == null"
                        @click="nextPage"
                    >
                        Next
                    </button>
                    <button
                        v-if="pageNum == 6"
                        :disabled="!selectedNPC.campaign_id"
                        @click="isEditing ? editNPC() : createNPC()"
                    >
                        {{ isEditing ? 'Edit' : 'Add' }}
                    </button>
                </div>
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

.campaign-selection {
    margin-bottom: 1rem;
}

.campaign-list {
    display: flex;
    flex-direction: column;
    gap: 10px;
    max-height: 250px;
    overflow-y: auto;
    margin-top: 10px;
}

.campaign-option {
    padding: 10px 16px;
    border: 1px solid #1e1a47;
    border-radius: 6px;
    background-color: transparent;
    color: inherit;
    font-size: 1rem;
    cursor: pointer;
}

.campaign-option:hover {
    color: #eeeeee;
    background-color: rgba(30, 26, 71, 0.3);
}

.campaign-option.selected {
    background-color: #1e1a47;
    color: #eeeeee;
    font-weight: bold;
}

.popup-actions {
    display: flex;
    justify-content: center;
    gap: 10px;
    margin-top: 1rem;
}

</style>