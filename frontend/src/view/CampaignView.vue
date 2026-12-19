<script setup>
import { ref, onMounted, onBeforeUnmount } from 'vue'
import { useRouter } from 'vue-router'
import { isTokenExpired } from '@/services/auth';
import { connectWebSocket, handleSendMessage, handleTokenMovement, handleMapMovement, handleSendDice, handleTokenVisibility, updateMaps, updateTokens, updateToolBar, handleMapResize } from '@/services/websockets'
import axios from 'axios'
import CampaignToolbar from '@/components/Campaign/CampaignToolbar.vue';
import Chatroom from '@/components/Chat/Chatroom.vue'
import MapCanvas from '@/components/Map/MapCanvas.vue';
import Token from '@/components/Map/TokenLayer.vue'
import InvitePopUp from '@/components/Campaign/InvitePopUp.vue';
import REGPopup from '@/components/Campaign/REGPopup.vue'
import Popup from '@/components/Other/Popup.vue';
import ContextMenu from '@/components/Other/ContextMenu.vue';
import IniativeTracker from '@/components/Campaign/IniativeTracker.vue';
import { useBannerTimer } from '@/services/timer';
// import { errorMessages } from 'vue/compiler-sfc';

const router = useRouter()
const { startBannerTimer } = useBannerTimer()

const isLoading = ref(false)
const isInviteOpen = ref(false)
const isGenerateEncounterOpen = ref(false)
const isEncounterGeneratedOpen = ref(false)
const isCreateToken = ref(false)
const strict = ref(false)
const showTokenMenu = ref(false)
const showMapMenu = ref(false)
const isIniativeTracking = ref()
const isActive = ref()
const isError = ref(false)

const token = ref(sessionStorage.getItem('token'))
const username = ref(sessionStorage.getItem('username'))
const encounter = ref('')
const userRole = ref('')
const errorMessage = ref('')

const campaignID = ref(null)
const sessionID = ref(null)
const mapCanvasRef = ref(null)

const activeMembers = ref(0)
const numEnemies = ref(1)
const menuX = ref(0)
const menuY = ref(0)

const difficulty = ref('Easy')
const iniative = ref([])
const selectedCharacter = ref([])
const selectedEnemies = ref([])
const enemies_types = ref({
    "aberration": false,
    "Beast": false,
    "celestial": false,
    "construct": false,
    "dragon": false,
    "elemental": false,
    "fey": false,
    "fiend": false,
    "giant": false,
    "humanoid": false,
    "montrosity": false,
    "ooze": false,
    "plant": false,
    "undead": false
})

const tokens = ref({})
const maps = ref({})
// const dimensions = ref({width: 0, height: 0})

const characters = ref({
})

const targetToken = ref({})
const targetMap = ref({})
const tokenContextMenuActions = ref([
    // {label: 'Edit', action: 'edit'},
    {label: 'Delete', action: 'deleteToken'},
    {label: 'Hide', action: 'hide'},
    {label: 'Unhide', action: 'unhide'}
])
const mapContextMenuActions = ref([
    {label: 'Add Character Token', action: 'addCharacterToken'},
    // {label: 'Add Enemy Token', action: 'addEnemyToken'},
    {label: 'Move Back', action: 'moveMapBack'},
    {label: 'Move Forward', action: 'moveMapForward'},
    {label: 'Delete', action: 'deleteMap'}
])

const showContextMenu = (event, token) => {
    event.preventDefault();
    showMapMenu.value = false;
    showTokenMenu.value = true;
    targetToken.value = token;
    menuX.value = event.clientX;
    menuY.value = event.clientY;
}

const showMapContextMenu = (event, map) => {
    event.preventDefault();
    showTokenMenu.value = false;
    showMapMenu.value = true;
    targetMap.value = map;
    menuX.value = event.clientX;
    menuY.value = event.clientY;
}

const closeContextMenu = () => {
    showTokenMenu.value = false;
    showMapMenu.value = false;
}

function handleContextMenu(action) {
    console.log(action);
    console.log(targetToken.value);
    if (action === 'edit') {
        console.log("Edit not implemented");
    } else if (action === 'deleteToken') {
        deleteToken(targetToken.value)
    } else if (action === 'addCharacterToken') {
        // Grabs users characters and lets them choose one
        console.log("Character token")
        getCharacters()
        isCreateToken.value = true;
    } else if (action === 'addEnemyToken') {
        // For now just creates a token with a enemy name
        console.log("Enemy token")
    } else if (action === 'hide') {
        targetToken.value.visible = false;
        handleVisibility()
    } else if (action === 'unhide') {
        targetToken.value.visible = true;
        handleVisibility()
    } else if (action === 'moveMapBack') {
        targetMap.value.z_index = Math.max(targetMap.value.z_index - 1, 0);
        console.log("Current z-index: ", targetMap.value.z_index)
    } else if (action === 'moveMapForward') {
        targetMap.value.z_index = Math.min(targetMap.value.z_index + 1, 4);
        console.log("Current z-index: ", targetMap.value.z_index)
    } else if (action === 'deleteMap') {
        handleDeleteMap(targetMap.value)
    }
}


// I need to check if the user is allowed
// I have the campaignMember table to use to validate users but haven't set it up yet
// const validateUser = async () => {
//     const response = await axios.get('http:localhost:8000/campaign/{campaignID}/validate', {
//         headers: { Authorization: `Bearer ${token.value}` }
//     });
//     if (response.data == false) {
//         router.push('/campaign-dashboard')
//     }
// }

const handleMapSelected = async (file) => {
    campaignID.value = sessionStorage.getItem('campaignID')
    if (campaignID.value == null || campaignID.value == 'null') {
        console.error("No campaign id!")
        alert("Unable to upload map")
        return;
    } else if (isLoading.value) {
        console.log("Attempt already made")
        return;
    }

    isLoading.value = true;
    try {
        const {width, height} = await getImageDimensions(file)
        const top = getTopZIndex() + 1
        console.log("Zindex yay: ", top)
        const formData = new FormData();
        formData.append('map_file', file)
        formData.append('width', width)
        formData.append('height', height)
        formData.append('z_index', top)
        formData.append('fog_enabled', false)

        await axios.post(`http://localhost:8000/${campaignID.value}/upload-map/`, formData,
        {
            headers: { 
                Authorization: `Bearer ${token.value}`,
                'Content-Type': 'multipart/form-data'
            }
        });

        updateMaps(socket)
    } catch (error) {
        console.error("Failed to upload map:", error)
    } finally {
        // await mapCanvasRef.value?.getMap()
        getMaps()
        isLoading.value = false;
    }
}

function getImageDimensions(file) {
    return new Promise((resolve, reject) => {
        const img = new Image();
        const url = URL.createObjectURL(file);

        img.onload = () => {
            resolve({
                width: img.naturalWidth,
                height: img.naturalHeight
            });
            URL.revokeObjectURL(url);
        };

        img.onerror = () => {
            URL.revokeObjectURL(url);
            reject(new Error("Failed to load image dimensions"));
        };

        img.src = url;
    });
}

const getTopZIndex = () => {
  const mapList = Object.values(maps.value)
  if (mapList.length === 0) return 0

  return Math.max(...mapList.map(m => m.z_index))
}

const handleDeleteMap = async () => {
    console.log("This is the map: ", targetMap.value.map_id)
    const response = await axios.post(`http://localhost:8000/campaign/${campaignID.value}/delete-map`,
        { 
            
            map_id: targetMap.value.map_id,
            session_id: sessionID.value
        },
        { headers: { Authorization: `Bearer ${token.value}` } }
    )
    delete maps.value[targetMap.value.map_id];
    targetMap.value = {}
    getMaps()
}

// Opens up the popup to copy the invite code
const handleInviteCode = () => {
    isInviteOpen.value = true;
}


const showEncounterError = (message) => {
    errorMessage.value = message
    isError.value = true
    startBannerTimer(isError)
}

const handleEncounterGenerator = async () => {
    if (Object.keys(tokens.value).length > 15) {
        showEncounterError("You have reached the token cap for this campaign.")
        return
    }
    if (isLoading.value) return

    token.value = sessionStorage.getItem('token')
    campaignID.value = sessionStorage.getItem('campaignID')

    // Clear the previous result
    encounter.value = ''
    isEncounterGeneratedOpen.value = false
    isLoading.value = true

    try {
        const response = await axios.post(`http://localhost:8000/campaign/${campaignID.value}/generate-encounter/`,
            {
                num_players: activeMembers.value,
                monster_type: selectedEnemies.value,
                num_enemies: numEnemies.value,
                strict: false, // was hardcoded to false
                difficulty: difficulty.value
            },
            { headers: { Authorization: `Bearer ${token.value}` } }
        )

        const monsters = response.data?.monsters
        if (!Array.isArray(monsters) || monsters.length === 0) {
            showEncounterError("No monsters matched your criteria.")
            return
        }

        encounter.value = response.data
        isEncounterGeneratedOpen.value = true
        await createEnemyToken(monsters)
        handleGenerateClose()
    } catch (error) {
        console.error("Failed to generate encounter:", error.response?.data ?? error)
        showEncounterError("Could not generate an encounter. Try different criteria.")
    } finally {
        isLoading.value = false
    }
}

const handleGeneratePopup = () => {
    isGenerateEncounterOpen.value = true;
}

const handleSession = async (newState) => {
    try {
        const response = await axios.post(`http://localhost:8000/campaign/${campaignID.value}/start-session`, 
            { is_active: newState },
            { headers: { Authorization: `Bearer ${token.value}` } }
        )
        updateToolBar(socket)
    } catch (error) {
        console.error("Failed to start session", error)
        isActive.value = !newState
    }
}

const getCharacters = async () => {
    const response = await axios.get("http://localhost:8000/characters",
            { headers: {Authorization: `Bearer ${token.value}`}}
    )
    characters.value = response.data

    if (!characters) {
        console.log("Eror, no characters")
    }
}

const createEnemyToken = async (monsters) => {
    console.log("Monsters",monsters)
    // console.log("MonsterID",monsters.monster.monster_id)
    const tokenData = monsters.map(monster => ({
        session_id: Number(sessionID.value),
        monster_id: monster.monster_id,
        monster_name: monster.monster_name,
        x: menuX.value,
        y: menuY.value,
        current_hp: monster.max_hp,
        max_hp: monster.max_hp,
        image_path: monster.image_path,
        visible: true
    }));
    console.log("Token data: ", tokenData)
    try {
        const response = await axios.post("http://localhost:8000/create-tokens", 
            tokenData,
            { headers: { Authorization: `Bearer ${token.value}` } }
        )
        console.log(response.data)
        response.data.forEach((monster) => {
            tokens.value[monster.token_id] = monster
        })
        
        updateTokens(socket)
        tokenData.value = null
    } catch (error) {
        console.error("Failed to create monster tokens", error)
    }
}

const createCharacterToken = async (character) => {
    if (Object.keys(tokens.value).length > 15) {
        errorMessage.value = "You have capped the amount of tokens per campaign"
        isError.value = true
        startBannerTimer(isError)
        return
    }
    selectedCharacter.value = character;
    try {
        const response = await axios.post("http://localhost:8000/create-token", {
            session_id: sessionID.value,
            character_id: selectedCharacter.value.character_id,
            character_name: selectedCharacter.value.name,
            x: menuX.value,
            y: menuY.value,
            current_hp: selectedCharacter.value.current_hp,
            max_hp: selectedCharacter.value.max_hp,
            image_path: selectedCharacter.value.image_path ?? null,
            visible: true,
            color: 'green'
            },
            { headers: { Authorization: `Bearer ${token.value}` } }
        )
        console.log(response.data)
        tokens.value[response.data.token_id] = response.data;
        isCreateToken.value = false;
        updateTokens(socket)
    } catch (error) {
        console.error("TOken creation", error.response?.data)
    }
}

const deleteToken = async (selectedToken) => {
    await axios.post(`http://localhost:8000/campaign/${campaignID.value}/delete-token`, 
        { 
            session_id: sessionID.value,
            token_id: selectedToken.token_id
         },
        { headers: { Authorization: `Bearer ${token.value}` } }
    )
    delete tokens.value[selectedToken.token_id];
    updateTokens(socket)
}

const messages = ref([])
const inputText = ref('')
const socket = ref(null)


const getTokens = async () => {
    const response = await axios.post(`http://localhost:8000/${campaignID.value}/get-tokens`,
        { session_id: sessionID.value },
        { headers: { Authorization: `Bearer ${token.value}` } }
    )
    

    tokens.value = Object.fromEntries(
        response.data.map(token => [token.token_id, token])
    )
}

const getMaps = async () => {
    const response = await axios.get(`http://localhost:8000/${campaignID.value}/get-maps`,
        { headers: { Authorization: `Bearer ${token.value}` } }
    )
    console.log("Map data: ", response.data)
    // response.data.forEach((map) => {
    //         maps.value[map.map_id] = map
    //     })
    response.data.forEach((map) => {
        maps.value[map.map_id] = {
            ...map,
            x: map.x ?? 0,
            y: map.y ?? 0
        }
    })
}

const getSession = async () => {
    const response = await axios.get(`http://localhost:8000/campaign/${campaignID.value}/get-session`)
    if (response.data.status === 'ACTIVE') {
        isActive.value = true;
    } else {
        isActive.value = false;
    }
}

// Checks to see if token is expires (I have a import that does the work though so maybe switch to that)
onMounted(() => {
    if (!token.value || isTokenExpired(token.value)) {
        sessionStorage.removeItem('token')
        sessionStorage.removeItem('username')
        router.push('/login')
    }

    username.value = sessionStorage.getItem('username')
    campaignID.value = sessionStorage.getItem('campaignID')
    sessionID.value = sessionStorage.getItem('sessionID')
    userRole.value = sessionStorage.getItem('role')

    getTokens()
    getMaps()
    getSession()
    
    if (token.value && !isTokenExpired(token.value)) {
        connectWebSocket(campaignID, sessionID, socket, username, activeMembers, messages, tokens, maps, getMaps, getTokens, getSession)
    }
});

onBeforeUnmount(() => {
    socket.value?.close()
})

function resetREG() {
    numEnemies.value = 1
    menuX.value = 0
    menuY.value = 0
    selectedEnemies.value = []

}

function handleGrid() {
    mapCanvasRef.value?.handleToggleGrid()
}

function handleIniative() {
    isIniativeTracking.value = true;
    console.log("I do in fact reach here", tokens.value)
    for (const t in tokens.value) {
        console.log("Here is a token value", tokens.value[t].character_name || tokens.value[t].monster_name || tokens.value[t].npc_name)
        const init = (getRandomInt(1,20))
        iniative.value.push({
            id: t,
            name: tokens.value[t].character_name || tokens.value[t].monster_name || tokens.value[t].npc_name,
            init
        })
        // iniative.value.push(tokens.value[t].init)
    }
    iniative.value = iniative.value.toSorted((a, b) => b.init - a.init);
}

function getRandomInt(min, max) {
  min = Math.ceil(min);
  max = Math.floor(max);
  return Math.floor(Math.random() * (max - min + 1)) + min;
}

// getRandomInt(1, 10); // Returns 1 through 10
// You need to display this through websockets don't forget
function handleNextTurn() {
    const current = iniative.value.shift()
    if (current) {
        iniative.value.push(current)
    }
}

function handleClearIniative() {
    iniative.value = [];
    isIniativeTracking.value = false;
}

function handleMapMove(movement) {
    handleMapMovement(socket, movement)
}

function handleMapSize(movement) {
    console.log("Here i am")
    handleMapResize(socket, movement)
}

function handleTokenMove(movement) {
    handleTokenMovement(socket, movement)
}

function handleVisibility() {
    console.log("I am the dm", sessionStorage.getItem('role'))
    handleTokenVisibility(socket, targetToken.value)
}

function handleSend() {
    handleSendMessage(socket, inputText, username)
}

function handleDiceRoll(notation, total) {
    console.log("I reach campaign view", notation)
    handleSendDice(socket, notation, total)
}

function handleGenerateClose() {
    isGenerateEncounterOpen.value = false
    resetREG()
}
</script>

<template>
    <div class="layout">
        <CampaignToolbar 
        v-model:is-active="isActive"
        v-model:is-iniative-tracking="isIniativeTracking"
        v-model:user-role="userRole"
        class="campaign-toolbar-container" 
        @map-selected="handleMapSelected" 
        @invite-pop-up="handleInviteCode" 
        @generate_encounter="handleGeneratePopup" 
        @manage-session="handleSession" 
        @toggle-grid="handleGrid"
        @iniate="handleIniative"
        />
        <div class="map-container">
            <IniativeTracker v-if="isIniativeTracking">
                <div v-for="(item, index) in iniative" :key="item.id ?? index" class="initiative-row">
                    {{ item.name }}
                    {{ item.init }}
                </div>
                <button @click="handleNextTurn()">Next Turn</button>
                <button @click="handleClearIniative()">End</button>
            </IniativeTracker>
            <div class="overlapping-child">
                <MapCanvas ref="mapCanvasRef" v-model="maps" class="map-canvas" @move-map="handleMapMove" @contextmenu="showMapContextMenu" @resize-map="handleMapSize"/>
                <div v-if="showMapMenu" class="overlay" @click="closeContextMenu">
                    <ContextMenu :actions="mapContextMenuActions" :x="menuX" :y="menuY" @action-clicked="handleContextMenu" />
                </div>
                <Token v-model="tokens" class="token-layer" @move-token="handleTokenMove" @contextmenu="showContextMenu" />
                <div v-if="showTokenMenu" class="overlay" @click="closeContextMenu">
                    <ContextMenu :actions="tokenContextMenuActions" :x="menuX" :y="menuY" @action-clicked="handleContextMenu" />
                </div>
            </div>
        </div>
        <Chatroom :messages="messages" class="chatroom" @dice-roll="handleDiceRoll">
            <div class="chatroom-text">
                <input v-model="inputText" type="text" placeholder="Type a message..." @keyup.enter="handleSend" />
                <button @click="handleSend">Send</button>
            </div>
        </Chatroom>
        <div class="popup">
            <InvitePopUp :is-open="isInviteOpen" @close="isInviteOpen = false" />
            <Popup :is-open="isGenerateEncounterOpen" @close="handleGenerateClose">
                <div class="monster-types">
                    <div class="row" v-for="(value, key) in enemies_types" :key="key">
                        <p>{{ key }}</p>
                        <input type="checkbox" :value="key" v-model="selectedEnemies"  />
                    </div>
                </div>
                <div class="row">
                    <p>Number of monsters</p>
                    <input 
                        v-model="numEnemies" 
                        type="number" 
                        placeholder="1" 
                        :min="1" 
                        :max="5" 
                        @input="numEnemies = Math.min(5, Math.max(1, Math.trunc(Number($event.target.value) || 1)))" 
                    />
                </div>
                <div class="row">
                    <p>Calculate strictly?</p>
                    <input v-model="strict" type="checkbox" />
                </div>
                <div class="row">
                    <p>Choose difficulty</p>
                    <select v-model="difficulty" placeholder="easy">
                        <option>Easy</option>
                        <option>Medium</option>
                        <option>Hard</option>
                    </select>
                </div>
                <button @click="handleEncounterGenerator">Add</button>
            </Popup>
            <Popup :is-open="isCreateToken" @close="isCreateToken = false">
                <button @click="createCharacterToken(character)" v-for="character in characters" :key="character.character_id">
                    <p>{{ character.name }}</p>
                </button>
            </Popup>
            <REGPopup :is-open="isEncounterGeneratedOpen" @close="isEncounterGeneratedOpen = false">
                <p v-bind="encounter">Cost: {{ encounter.cost }}</p>
                <div v-for="monster in encounter.monsters" :key="monster.monster_id">
                    <p>Name: {{ monster.monster_name }}</p>
                    <p>Experience Points: {{ monster.experience_points }}</p>
                    <p>Type: {{ monster.monster_type }}</p>
                </div>
            </REGPopup>
            <Popup :is-open="isError" @close="isError = false">
                <p>{{ errorMessage }}</p>
            </Popup>
        </div>
    </div>
</template>

<style scoped>
.layout {
    position: relative;
    display: flex;
    width: 100vw;
    height: calc(100vh - 96px);
    overflow: hidden;
}

.chatroom {
    flex: 0 0 250px;
    width: 250px;
    height: 100%;
}

.map-container {
    position: relative;
    flex: 1 1 auto;
    display: flex;
    margin: auto;
    border: solid black;
    height: 87vh;
    max-width: 200vh;
    min-width: 0;
    overflow: hidden;
}

.overlapping-child {
    position: relative; 
    top: 0;
    left: 0;
    width: 100%;
    height: 100%;
}

.map-canvas, .token {
    position: absolute;
    inset: 0;
}

.campaign-toolbar-container {
    display: flex;
    flex-direction: column;
}

.popup-backdrop {
  position: fixed;
  top: 0; left: 0; width: 100%; height: 100%;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  justify-content: center;
  align-items: center;
  z-index: 5;
}
.popup-box {
  background: white;
  padding: 2rem;
  border-radius: 8px;
  text-align: center;
  z-index: 5;
}

.row {
    display: grid;
    grid-template-columns: 1fr auto;
    align-items: center;
    gap: 12px;
    padding: 8px 12px;
    margin-bottom: 6px;
    border-radius: 4px;
    border: 1px solid #e0e0e0;
}

.row p {
    margin: 0;
}

.monster-types {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 8px;
}

.map-canvas {
    position: absolute;
    inset: 0;
    z-index: 1;
}

.token-layer {
    position: absolute;
    inset: 0;
    z-index: 3;
    pointer-events: none;
}

.overlay {
    position: fixed;
    inset: 0;
    z-index: 49;
    background: transparent;
}

.context-menu {
    position: fixed;
    z-index: 50;
}

.overlay::before {
  content: '';
  position: absolute;
  width: 100%;
  height: 100%;
}

.overlay:hover {
  cursor: pointer;
}
</style>