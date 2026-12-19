<script setup>
import { ref, } from 'vue'
import { useRouter } from 'vue-router'
import axios from 'axios'


const router = useRouter();
const props = defineProps({ isOpen: Boolean })
const emit = defineEmits(['close', 'joined'])
const token = ref('');
const inviteCode = ref('');
const isJoining = ref(false);


const close = () => {
    inviteCode.value = '';
    isJoining.value = false
    emit('close')
}

// Allows another user to join a campaign made by another user
const handleJoinGame = async () => {
    const code = inviteCode.value.trim()
    if (code.length !== 8) {
        inviteCode.value = '';
        return;
    }

    isJoining.value = true;

    try {
        token.value = sessionStorage.getItem('token');
        const response = await axios.post('http://localhost:8000/campaign/join-campaign/', 
        { invite_code: code },
        { headers: {Authorization: `Bearer ${token.value}`} });

        const match = response.data?.redirectUrl?.match(/\/campaign\/(\d+)/)
        const campaignId = match ? match[1] : null

        if (campaignId) {
        sessionStorage.setItem('campaignID', campaignId)
        } else {
        sessionStorage.removeItem('campaignID')
        }

        console.log('campaignID:', sessionStorage.getItem('campaignID')) // "30"
        emit('joined', response.data)
        close()

        router.push(response.data.redirectUrl)
    } catch (error) {
        console.error("Error joining game", error)
    } finally {
        isJoining.value = false;
    }
}
</script>

<template>
    <div v-if="isOpen" class="popup-backdrop" @click.self="close">
        <div class="popup-box">
            <h2>Join Game</h2>
            <input v-model="inviteCode" type="text" placeholder="Enter code..."/>
            <button :disabled="isJoining" @click="handleJoinGame">{{ isJoining ? 'Joining...' : 'Join game' }}</button>
            <button @click="close">Close</button>
        </div>
    </div>
</template>

<style scoped>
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
  background: #834913;
  padding: 2rem;
  border-radius: 8px;
  text-align: center;
}
.code {
  font-family: monospace;
  font-size: 1.25rem;
  letter-spacing: 0.1em;
}
</style>