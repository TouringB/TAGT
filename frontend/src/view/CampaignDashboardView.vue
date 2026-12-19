<script setup>
import { ref, onMounted } from 'vue';
import { useRouter } from 'vue-router'
import { isTokenExpired } from '@/services/auth';
import axios from 'axios'
import Popup from '@/components/Other/Popup.vue'
import JoinPopup from '@/components/Campaign/JoinPopUp.vue';
import { useBannerTimer } from '@/services/timer';

const router = useRouter()
const { startBannerTimer } = useBannerTimer()
//

const isLoading = ref(false)
const isPopupOpen = ref(false)
const isInvitePopupOpen = ref(false)
const isDeletePopupOpen = ref(false)
const isCampaignManager = ref(false)
const clickCampaign = ref(false)
const isSuccess = ref(false)

const username = ref('')
const token = ref(sessionStorage.getItem("token"))
const userRole = ref(sessionStorage.getItem("role"))
const title = ref('')
const description = ref('')
const deleteCampaignTitle = ref('')
const errorMessage = ref('')

const ownedCampaigns = ref({})
const joinedCampaigns = ref({})


// Grabs the users campaigns and displays them
const getCampaigns = async () => {
    isLoading.value = true;

    // Checks to see if the user is still logged in
    if (!token.value || isTokenExpired(token.value)) {
        // sessionStorage.removeItem('token')
        // sessionStorage.removeItem('username')
        sessionStorage.clear()
        router.push('/login')
    } else {
        username.value = sessionStorage.getItem('username')

        try {
            const response = await axios.get("http://localhost:8000/campaign-dashboard/", {
                headers: { Authorization: `Bearer ${token.value}` }
            });
            console.log(response.data)
            ownedCampaigns.value = response.data.owned_campaigns
            joinedCampaigns.value = response.data.joined_campaigns
        } catch (error) {
            console.error("Error getting campaign information", error)
        } finally {
            isLoading.value = false
        }
    }
}

const createCampaign = async () => {
    if (title.value.length == 0 || isLoading.value) {
        clickCampaign.value = true
        errorMessage.value = 'Title length is to short or attempt is already in progress.'
        startBannerTimer(clickCampaign)
        console.log("Title length is too short or attempt is already in progress")
        title.value = ''
        description.value = ''
        return
    }

    isLoading.value = true
    try {
        await axios.post('http://localhost:8000/create-campaign/', {
            title: title.value, 
            description: description.value 
        },
        { headers: { Authorization: `Bearer ${token.value}` } }
        );
        // Reset values after success
        title.value = ''
        description.value = ''
        isPopupOpen.value = false
        await getCampaigns() // updates campaigns displayed
    } catch (error) {
        console.error("Error creating campaign", error)
    } finally {
        isLoading.value = false
    }
}

const deleteCampaign = async () => {
    if (title.value !== deleteCampaignTitle.value) {
        deleteCampaignTitle.value = ''
        clickCampaign.value = true
        errorMessage.value = 'Title name does not match, try again.'
        startBannerTimer(clickCampaign)
        console.log("Name not matched")
        return
    }
    isLoading.value = true
    try {
        await axios.post(`http://localhost:8000/delete-campaign/${sessionStorage.getItem('campaignID') }`, {
            title: deleteCampaignTitle.value
        },
        { headers: { Authorization: `Bearer ${token.value}` } }
        );
        // Reset values after success
        title.value = '';
        description.value = '';
        deleteCampaignTitle.value = '';
        isDeletePopupOpen.value = false;
        await getCampaigns() // updates campaigns displayed
    } catch (error) {
        console.error("Error deleting campaign", error)
    } finally {
        isLoading.value = false;
    }
}

const removeCampaign = async () => {
    if (title.value !== deleteCampaignTitle.value) {
        deleteCampaignTitle.value = ''
        console.log("Name not matched")
        clickCampaign.value = true
        errorMessage.value = 'Title name does not match, try again.'
        startBannerTimer(clickCampaign)
        console.log("Title name does not match, try again.")
        return
    }
    console.log("I do reach before removing")
    isLoading.value = true;
    try {
        await axios.post(`http://localhost:8000/remove-campaign/${sessionStorage.getItem('campaignID') }`, {
            title: deleteCampaignTitle.value
        },
        { headers: { Authorization: `Bearer ${token.value}` } }
        );
        // Reset values after success
        title.value = '';
        description.value = '';
        deleteCampaignTitle.value = '';
        isDeletePopupOpen.value = false;
        await getCampaigns() // updates campaigns displayed
    } catch (error) {
        console.error("Error deleting campaign", error)
    } finally {
        isLoading.value = false;
    }
}

const handleDelete = () => {
    isCampaignManager.value = false;
    isDeletePopupOpen.value = true;
}

// When a campaign is clicked, it will grab the id & invite code, then redirect to the campaign
const handleCampaign = (item) => {
    title.value = item.title;
    description.value = item.description;
    sessionStorage.setItem('campaignID', item.campaign_id)
    sessionStorage.setItem('inviteCode', item.invite_code)
    sessionStorage.setItem('sessionID', item.session_id)
    sessionStorage.setItem('role', item.role)
    userRole.value = item.role;
    isCampaignManager.value = true;
}

const openCampaign = () => {
    isCampaignManager.value = false;
    title.value = '';
    description.value = '';
    const campaignID = sessionStorage.getItem('campaignID')
    router.push(`/campaign/${campaignID.value}`)
}

// User clicks join game, then has the popup show asking for invite code
const handleJoinGame = () => {
    isInvitePopupOpen.value = true
}

const formatDate = (dateString) => {
    if (!dateString) return ''
        const date = new Date(dateString)
        return new Intl.DateTimeFormat('en-US', {
        month: 'long',
        day: 'numeric',
        year: 'numeric'
    }).format(date)
}

const handleClose = () => {
    title.value = ''
    description.value = ''
    isCampaignManager.value = false
}

// Starts with the campaigns the user created displayed
onMounted(() => {
    getCampaigns()
});

</script>

<template>
    <div class="campaign-dashboard">
        <div class="dashboard-header">
            <h1>Campaign Dashboard</h1>
            <p>Welcome, {{ username }}</p>
        </div>
        <div class="dashboard-content">
            <button class="campaign-box" @click="isPopupOpen = true">+</button>
            <button class="campaign-box" v-for="item in ownedCampaigns" :key="item.campaign_id" @click="handleCampaign(item)">
                <p>Title: {{ item.title }}</p>
                <p>Created At: {{ formatDate(item.created_at) }}</p>
                <p>Updated At: {{ formatDate(item.updated_at) }}</p>
            </button>
        </div>
        <div class="dashboard-content">
            <button class="campaign-box" @click="handleJoinGame">Join Session</button>
            <button class="campaign-box" v-for="item in joinedCampaigns" :key="item.campaign_id" @click="handleCampaign(item)">
                <p>Title: {{ item.title }}</p>
                <p>Created At: {{ formatDate(item.created_at) }}</p>
                <p>Updated At: {{ formatDate(item.updated_at) }}</p>
            </button>
        </div>
        <div class="popup">
            <Popup :is-open="isPopupOpen" @close="isPopupOpen = false">
                <ul>
                    <li>
                        <input 
                            v-model="title" 
                            placeholder="Title" 
                            :maxlength="20"
                        />
                    </li>
                    <li>
                        <textarea 
                            v-model="description" 
                            placeholder="Enter your campaign description"
                            :maxlength="250"  
                        ></textarea>
                    </li>
                </ul>
                <button @click="createCampaign">Add</button>
            </Popup>
            <!-- Opens up the campaign manager popup -->
            <Popup :is-open="isCampaignManager" @close="handleClose">
                <h1>Campaign Manager</h1>
                <ul>
                    <li>
                        <p>{{ title }}</p>
                    </li>
                    <li>
                        <p>{{ description }}</p>
                    </li>
                    <li>
                        <button @click="openCampaign">Open</button>
                        <button @click="handleDelete">{{userRole == 'DUNGEON MASTER' ? 'Delete' : 'Remove'}}</button>
                    </li>
                </ul>
            </Popup>
            <!-- Confirm title to delete campaign -->
            <Popup :is-open="isDeletePopupOpen" @close="isDeletePopupOpen = false">
                <p v-if="clickCampaign">{{ isSuccess ? 'Campaign Created' : errorMessage }}</p>
                <ul>
                    <li>
                        <p>{{title}}</p>
                        <p>Type in title of the campaign you want to delete</p>
                        <input v-model="deleteCampaignTitle" placeholder="Title" />
                    </li>
                </ul>
                <!-- Need to update, handleDelete allows players to delete others campaigns -->
                <button @click="userRole == 'DUNGEON MASTER' ? deleteCampaign() : removeCampaign()">{{userRole == 'DUNGEON MASTER' ? 'Delete' : 'Remove'}}</button>
            </Popup>
        </div>
        <div>
            <JoinPopup :is-open="isInvitePopupOpen" @close="isInvitePopupOpen = false" />
        </div>
    </div>
    <Popup />
</template>

<style scoped>
.campaign-dashboard {
    position: relative;
    height: calc(100vh - 91px);
    box-sizing: border-box;
}

.dashboard-content {
    display: flex;
    height: 60%;
    width: 90%;
    margin: 5% auto;
    border: 1px solid #1e1a47;
    gap: 20px;
    border-radius: 8px;
    overflow: hidden;
    background-color: #834913;
}

.dashboard-content p {
    font-size: 20px;
}

button.campaign-box {
    /* z-index: 1; */
    cursor: pointer;
    font-size: 1.5rem;
}

button.campaign-box:hover,
button.campaign-box:focus-visible {
    color: #eeeeee;
    /* border-color: green; */
    outline: none;
}

.campaign-box {
    display: flex;
    flex-direction: column;
    margin: 20px;
    gap: 10px;
    width: 20%;
    padding: 20px;
    border: 1px solid #ccc;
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

.popup ul {
    display: flex;
    flex-direction: column;
    align-items: center;
    padding: 0;
    gap: 12px;
    list-style: none;
}

.popup ul li input,
.popup ul li textarea {
    list-style: none;
    text-align: left;
    width: 250px;
}

.join-button {
    display: flex;
    justify-self: center;
}
</style>