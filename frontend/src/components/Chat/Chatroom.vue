<!-- Chatroom component -->
 <script setup>
 import Dice from './Dice.vue'
 import { ref, watch, nextTick, onMounted } from 'vue';

const props = defineProps({
    messages: {
        type: Array,
        required: true
    }
})

const messageBox = ref(null);

const scrollToBottom = async () => {
    await nextTick();
    if (messageBox.value) {
        messageBox.value.scrollTop = messageBox.value.scrollHeight;
    }
};


onMounted(() => {
    scrollToBottom();
});


watch(
    () => props.messages.length,
    () => {
        scrollToBottom();
    }
);



const emit = defineEmits(['dice-roll'])

function handleDice(notation, total) {
    emit('dice-roll', notation, total)
}
 </script>

 <template>
    <div class="chatroom-container">
        <div class="chatroom-message" ref="messageBox">
            <div class="chatroom-message-item" v-for="(message, index) in messages" :key="index">
                <p>
                    <strong v-if="message.username">{{ message.username }}: </strong>
                    {{ message.text ?? message }}
                </p>
            </div>
        </div>
        <Dice @dice-roll="handleDice"></Dice>
        <slot></slot>
    </div>
 </template>


 <style scoped>
.chatroom-container {
    border: 1px solid #1e1a47;
    padding: 10px;
    width: 300px;
    height: 100%;
    max-height: 100vh;
    display: flex;
    flex-direction: column;
    box-sizing: border-box;
    background-color: #834913;
}

.chatroom-message {
    flex: 1;
    min-height: 0;
    overflow-y: auto;
    display: flex;
    gap: 5px;
    flex-direction: column;
    border: #1e1a47 solid;
    padding: 8px;
    background-color: #5b8bb6;
}

.chatroom-message > :first-child {
    margin-top: auto;
}

.chatroom-message-item {
    margin-bottom: 5px;
}
/* Google AI */
.chatroom-message-item p {
    margin: 0; /* Clears default paragraph spacing */
    background: #1e1a47;
    padding: 6px 10px;
    border-radius: 8px;
    display: inline-block; /* Keeps bubbles from taking up 100% width */
}

.chatroom-text {
    display: flex;
    gap: 5px;
}

.chatroom-text input {
    flex: 1;
}
/* Google AI */
</style>