<!-- Navbar.vue -->
<script setup>
import { ref } from 'vue'

const isActive = ref(false);

const handleLogout = () => {
    sessionStorage.clear()
    isActive.value = false;
}
</script>


<template>
    <footer class="footer">
        <h1>The Adventurer's Guild Table</h1>
        <h4>Your Virtual Tabletop. Your story. Your Adventure.</h4>
        <line></line>
        <p>Version 1.0.0</p>
    </footer>
</template>

<style scoped>
.footer {
    position: fixed;
    display: flex;
    padding-left: 1rem;
    background: #834913;
    color: #eeeeee;
    bottom: 0;
    left: 0;
    width: 100%;
    flex-direction: column;
    border: #1e1a47 solid;
}

.footer h1,
.footer h4,
.footer p {
    margin: 0;
    line-height: 1.70;
}

.footer button {
    background: none;
    border: none;
    font: inherit;
    size: inherit;
    cursor: pointer;
}

.navbar button:hover {
    color: gray;
}

</style>