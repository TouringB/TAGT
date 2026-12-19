<!-- LoginForm.vue -->

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import axios from 'axios'
import { useBannerTimer } from '@/services/timer'
import { isLoggedIn, login } from '@/services/auth'

const router = useRouter()
const { startBannerTimer } = useBannerTimer()

const username = ref('')
const password = ref('')
const errorMessage = ref('')
const isLoading = ref(false)
const isSuccess = ref(false)
const clickLogin = ref(false)

const resetFields = () => {
    username.value = ''
    password.value = ''
}

// Log user in
const loginUser = async () => {
    clickLogin.value = true
    if (isLoading.value) return

    if (username.value === '' || password.value === '') {
        errorMessage.value = "All fields are required"
        startBannerTimer(clickLogin)
        resetFields()
        return
    } // Check for minimum length requirements
    // else if (username.value.length < 3 || password.value.length < 6) {
    //     errorMessage.value = "Username must be at least 3 characters and password must be at least 6 characters"
    //     return
    // }

    isLoading.value = true
    // Send login request to backend
    try {
        const response = await axios.post ('http://localhost:8000/login', {
            username: username.value,
            password: password.value
        })
        // Store the token in sessionStorage for future authenticated requests (not secure for production)
        sessionStorage.setItem('token', response.data.token)
        sessionStorage.setItem('username', response.data.username)
        errorMessage.value = ''
        // Handle successful login response (redirects to dashboard)

        sessionStorage.setItem('logged-in', 'true')
        login()
        if (response.data.redirectUrl) {
            router.push(response.data.redirectUrl)
        }
    } catch (error) {
        // console.log("Failure")
        clickLogin.value = true
        isSuccess.value = false
        errorMessage.value = 'Username or password is wrong.'
        startBannerTimer(clickLogin)
        resetFields()
        // console.error("Error fetching data from backend:", error)
    } finally {
        isLoading.value = false
    }
}

const handleRegister = () => {
    router.push("/register/")
}

onMounted(() => {
    sessionStorage.clear()
    isLoggedIn.value = false
    router.push("/login")
});
</script>

<template>
    <div class="login-form">
        <p v-if="clickLogin" class="success-banner">
            {{ isSuccess ? 'Login Successful' : errorMessage }}
        </p>
        <div class="login-form-text">
            <h1>Login</h1>
            <p>Username</p>
            <input 
                v-model="username" 
                placeholder="Username"
                :minlength="5"
                :maxlength="20"
            />
            <p>Password</p>
            <input 
                v-model="password" 
                type="password" 
                placeholder="Password" 
                @keyup.enter="loginUser"
            />
            <button :disabled="isLoading" @click="loginUser">Login</button>
            <p>Don't have an account?</p>
            <button @click="handleRegister">Register</button>
        </div>
        
    </div>
</template>

<style scoped>
.login-form {
    display: flex;
    position: relative;
    justify-content: center;
    justify-self: center;
    margin-top: 50px;
    text-align: center;
    list-style: none;
    border: #1e1a47 solid;
    background-color: #834913;
    width: 20%;
    height: 40vh;
}

.login-form button {
    display: block;
    margin-top: 5px;
    justify-self: center;
}

.login-form h1,p {
    margin-bottom: 4px;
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