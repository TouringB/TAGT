<script setup>
import { ref, onMounted } from 'vue'
import Footer from '@/components/Footer.vue'
import axios from 'axios'

const loading = ref(true)
const message = ref(null)

// Found on a website
const fetchMessage = async () => {
  try {
      const response = await axios.get('http://localhost:8000/')
      message.value = response.data
  } catch (error) {
      console.error("Error fetching data from backend:", error)
  } finally {
      loading.value = false;
  }
}


onMounted(() => {
  fetchMessage()
})
</script>

<template>
  <div class="helloWorld">
    <div v-if="loading" class="loading-text">Loading message...</div>
    <div v-else>
      <h1 class="typingEffect">{{ message }}</h1>
    </div>
  </div>
  <Footer />
</template>

<style scoped>
.helloWorld {
  font-size: 24px;
  text-align: center;
}

.loading-text {
  font-size: 32px;
  padding-top: 20px;
}

.typingEffect {
    width: 0;
    overflow: hidden; /* Ensure the text is not visible until the typewriter effect*/
    font-size: 32px;
    white-space: nowrap; /* Keeps the text on a single line */
    animation: typing 5s forwards;
  }

/* The typing animation */
@keyframes typing {
  from { width: 0 }
  to { width: 100% }
}
/*Typewriter effect from https://coderpad.io/blog/development/how-to-create-a-typewriter-effect-in-vue/*/
</style>