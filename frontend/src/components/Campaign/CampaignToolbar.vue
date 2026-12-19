<script setup>
import { ref } from 'vue'

const fileInputRef = ref(null);
const selectedImageFile = ref(null);
const emit = defineEmits(['map-selected', 'invite-pop-up', 'generate_encounter', 'manage-session', 'toggle-grid', 'iniate']);
const isActive = defineModel('isActive', {type: Boolean, default: false})
const isIniativeTracking = defineModel('isIniativeTracking', {type: Boolean, default: false})
const userRole = defineModel('userRole', {type: String})

// Found online, but pulls up the windows file explorer
function triggerFileInput() {
    fileInputRef.value.click();
}

// Found online, selects image and pass it as a file
function onFileSelected(event) {
    if (event.target.files.length > 0) {
        selectedImageFile.value = event.target.files[0];
        emit('map-selected', selectedImageFile.value)
    }
}

// Sends the signal to CampaignView to popup the invite information
function handleInvite() {
    emit('invite-pop-up', true)
}

// Sends the signal to CampaignView to generate an encounter, then display it to user
function handleGeneration() {
    emit('generate_encounter')
}

function handleGrid() {
    emit('toggle-grid')
}

function handleIniative() {
    emit('iniate')
}

function handleSessionClick() {
    if (isActive.value === true) {
        isActive.value = false;
        emit('manage-session', isActive.value)
    } else {
        isActive.value = true;
        emit('manage-session', isActive.value)
    }
}
</script>

<template>
    <div class="toolbar">
        <button @click="handleGrid">Toggle Grid</button> <!-- Toggle grid on/off -->
        <button :disabled="true">Toggle Layer</button> <!-- MapLayer > MapLayer1 > Fog of War -->
        <!-- <button :disabled="true">Edit/Play</button> 2.0 Version -->
        <button :disabled="userRole == 'PLAYER'" v-if="!isActive" @click="triggerFileInput">Upload map</button>
        <button :disabled="isIniativeTracking || userRole == 'PLAYER'" v-if="isActive" @click="handleIniative">Start Iniative</button>
        <input ref="fileInputRef" type="file" accept="image/*" style="display: none" @change="onFileSelected" />
        <button :disabled="userRole == 'PLAYER'" @click="handleGeneration">Random Encounter Generator</button>
        <button :disabled="userRole == 'PLAYER'" @click="handleInvite">Invite Players</button>
        <button :disabled="userRole == 'PLAYER'" @click="handleSessionClick">{{isActive ? 'Stop Session' : 'Start Session'}}</button>
    </div>
</template>

<style scoped>
/* .toolbar {
    color: #eeeeee
} */

.toolbar button {
    height: 17%;
}

.toolbar button:hover {
    background-color: #1e1a47;
}
</style>