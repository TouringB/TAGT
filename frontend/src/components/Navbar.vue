<!-- Navbar.vue -->
<script setup>
import { ref, watch } from 'vue'
import { isLoggedIn, logout, displayName } from '@/services/auth'
</script>


<template>
    <nav class="navbar">
        <ul class="navbar-text">
            <li>
                <RouterLink to="/campaign-dashboard">
                    <button>Home</button>
                </RouterLink>
            </li>
            <li>
                <RouterLink to="/characters">
                    <button>Characters</button>
                </RouterLink>
            </li>
            <li>
                <RouterLink to="/npc">
                    <button>NPCs</button>
                </RouterLink>
            </li>
            <!-- <li>Logout</li> -->
            <li v-show="isLoggedIn == true">
                <RouterLink to="/">
                    <button @click="logout">Logout</button>
                </RouterLink>
            </li>
            <li v-show="isLoggedIn == false">
                <RouterLink to="/login">
                    <button>Login</button>
                </RouterLink>
            </li>
        </ul>
        <p v-show="isLoggedIn" class="display-name">{{ displayName }}</p>
    </nav>
</template>

<style scoped>
.navbar {
    display: flex;
    justify-content: space-between;
    padding: 1rem;
    background: #834913;
    color: #eeeeee;
    border: #1e1a47 solid
}

.navbar-text {
    display: flex;
    list-style: none;
    gap: 1.5rem;
    font-size: 18px;
}

.navbar button {
    background: none;
    border: none;
    font: inherit;
    size: inherit;
    color: white;
    cursor: pointer;
}

.navbar button:hover {
    color: gray;
}

.display-name {
    margin: 0 1rem 0 auto;
    font-size: 18px;
}

</style>