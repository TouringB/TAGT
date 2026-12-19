<!-- RegisterForm.vue -->

<script setup>
import axios from 'axios'
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useBannerTimer } from '@/services/timer'


const router = useRouter()
const { startBannerTimer } = useBannerTimer()

const username = ref('')
const password = ref('')
const confirmPassword = ref('')
const errorMessage = ref('')
const isLoading = ref(false)
const isSuccess = ref(false)
const clickReg = ref(false)

// let timeoutId = null

// const startBannerTimer = () => {
//     clearTimeout(timeoutId)
//     timeoutId = setTimeout(() => {
//         clickReg.value = false
//     }, 10000)
// }

const resetFields = () => {
    username.value = ''
    password.value = ''
    confirmPassword.value = ''
}

const registerUser = async () => {
    clickReg.value = true
    if (isLoading.value) return
    if (password.value !== confirmPassword.value) {
        // console.log("Passwords arent valid")
        errorMessage.value = "Passwords do not match"
        startBannerTimer(clickReg)
        resetFields()
        return
    }
    else if (username.value === '' || password.value === '' || confirmPassword.value === '') {
        errorMessage.value = "All fields are required"
        startBannerTimer(clickReg)
        resetFields()
        return
    }

    isLoading.value = true
    try {
        await axios.post('http://localhost:8000/register/', {
        username: username.value,
        password: password.value
    })

    isSuccess.value = true

    startBannerTimer(clickReg)
    resetFields()

    router.push("/login")

    } catch {
        // console.error("Error fetching data from backend:", response.data.error)
        // console.log("Failure")
        clickReg.value = true
        isSuccess.value = false
        errorMessage.value = 'Username already exists.'
        startBannerTimer(clickReg)
        resetFields()
    } finally {
        resetFields()
        isLoading.value = false
        // clickReg.value = false
    }
    
}

// const timer = setTimeout(() => {
//     // console.log("10 seconds passed!");
//     clickReg.value = false
// }, 10000);
</script>

<template>
    <div class="register-form">
        <p v-if="clickReg" class="success-banner">
            {{ isSuccess ? 'Register Successful' : errorMessage }}
        </p>
        <ul class="register-form-text">
            <h1>Register</h1>
            <p>Username</p>
            <input 
                v-model="username" 
                placeholder="Username"
                :minlength="3"
                :maxlength="20"
            />
            <p>Password</p>
            <input 
                v-model="password" 
                type="password" 
                placeholder="Password"
                :minlength="5"
                :maxlength="50"
            />
            <p>Confirm Password</p>
            <input 
                v-model="confirmPassword" 
                type="password" 
                placeholder="Confirm Password" 
                :minlength="5"
                :maxlength="50"
                @keyup.enter="registerUser"
            />
            <li>
                <button :disabled="isLoading" @click="registerUser">Register</button>
            </li>
        </ul>
    </div>
</template>

<style scoped>
.register-form {
    display: flex;
    position: relative;
    justify-content: center;
    justify-self: center;
    text-align: center;
    margin-top: 50px;
    border: #1e1a47 solid;
    background-color: #834913;
    width: 20%;
    height: 45vh;
}

.register-form-text {
    list-style: none;
    padding: 0; /* Removes default 40px left padding on <ul> so inputs center truly */
    margin: 0;
}

.success-banner {
    position: absolute;
    /* top: -20%; */
    left: 0;
    right: 0;
    bottom: -20%;
    display: flex;
    justify-content: center;
    text-align: center;
    background-color: #834913;
    border: #1e1a47 solid;
}
</style>