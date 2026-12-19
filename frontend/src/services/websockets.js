export function connectWebSocket(campaignID, sessionID, socket, username, activeMembers, messages, tokens, maps, getMaps, getTokens, getSession) {
    if (!campaignID.value || !username.value) return

    const ws = new WebSocket(
        `ws://localhost:8000/ws/${sessionID.value}/${username.value}`
    )

    socket.value = ws

    ws.onopen = () => {
        console.log('Connected to campaign chat')
    }

    ws.onmessage = (event) => {
        try {
            const data = JSON.parse(event.data)
            // console.log("is token here",event.data)
            // console.log(data)
            if (data.type === "active_users") {
                activeMembers.value = data.count
            }
            else if (data.type === "movement") {
                tokens.value[data.token_id].x = data.x
                tokens.value[data.token_id].y = data.y
            }
            else if (data.type === "visibility") {
                tokens.value[data.token_id].visible = data.visibility
            }
            else if (data.type === "map-movement") {
                maps.value[data.map_id].x = data.x
                maps.value[data.map_id].y = data.y
                maps.value[data.map_id].width = data.width
                maps.value[data.map_id].height = data.height
            }
            else if (data.type === 'resize-map') {
                maps.value[data.map_id].width = data.width
                maps.value[data.map_id].height = data.height
            }
            else if (data.type === "chat-history") {
                messages.value = []

                data.messages.forEach(message => {
                    if (message.type === "dice-roll") {
                        messages.value.push({
                            username: message.username,
                            text: `${message.notation}: ${message.total}`
                        })
                    } else {
                        messages.value.push(message)
                    }
                })
            }
            else if (data.type === "dice-roll") {
                messages.value.push({username: data.username, text: `${data.notation}: ${data.total}`})
            }
            else if (data.username) {
                messages.value.push(data)
            }
            else if (data.type === 'get-tokens') {
                console.log("Getting tokens")
                getTokens(false)
            }
            else if (data.type === 'get-maps') {
                console.log("Getting maps")
                getMaps()
            }
            else if (data.type === 'session-update') {
                console.log("Getting session start/stop")
                getSession()
            }
        } catch {
            messages.value.push({ text: event.data, username: 'Unknown' })
        }
    }

    ws.onerror = (error) => {
        console.error('WebSocket error:', error)
    }

    ws.onclose = () => {
        console.log('Disconnected from campaign chat')
    }
}

export function handleSendMessage(socket, inputText, username) {
    const text = inputText.value.trim()

    if (!text || !socket.value || socket.value.readyState !== WebSocket.OPEN) {
        return
    }

    socket.value.send(JSON.stringify({
        type: "message",
        username: username.value,
        text
    }))

    inputText.value = ''
}

export function handleTokenMovement(socket, movement) {
    if (!socket?.value || socket.value.readyState !== WebSocket.OPEN) {
        console.log(socket.value)
        return
    }

    socket.value.send(JSON.stringify({
        type: "movement",
        token_id: movement.token_id,
        x: movement.x,
        y: movement.y,
        visibility: movement.visible
    }))
}

export function handleTokenVisibility(socket, movement) {
    if (!socket?.value || socket.value.readyState !== WebSocket.OPEN) {
        console.log(socket.value)
        return
    }
    
    socket.value.send(JSON.stringify({
        type: "visibility",
        token_id: movement.token_id,
        x: movement.x,
        y: movement.y,
        visibility: movement.visible
    }))
}

export function handleMapMovement (socket, movement) {
    if (!socket?.value || socket.value.readyState !== WebSocket.OPEN) {
        console.log(socket.value)
        return
    }
    console.log("X value", movement.x)
    console.log("Y value", movement.y)
    
    socket.value.send(JSON.stringify({
        type: "map-movement",
        map_id: movement.map_id,
        width: movement.width,
        height: movement.height,
        x: movement.x,
        y: movement.y
    }))
}

export function handleMapResize(socket, movement) {
    if (!socket?.value || socket.value.readyState !== WebSocket.OPEN) {
        console.log(socket.value)
        return
    }
    console.log("X value", movement.width)
    console.log("Y value", movement.height)
    
    socket.value.send(JSON.stringify({
        type: "map-movement",
        map_id: movement.map_id,
        width: movement.width,
        height: movement.height,
        x: movement.x,
        y: movement.y
    }))
}

export function handleSendDice(socket, notation, total) {
    if (!socket?.value || socket.value.readyState !== WebSocket.OPEN) {
        console.log(socket.value)
        return
    }

    socket.value.send(JSON.stringify({
        type: "dice-roll",
        notation: notation,
        total: total
    }))
}

export function updateToolBar(socket) {
    if (socket.value?.readyState === WebSocket.OPEN) {
        socket.value.send(JSON.stringify({
            type: 'session-update'
        }))
    }
}

export function updateTokens(socket) {
    if (socket.value?.readyState === WebSocket.OPEN) {
        socket.value.send(JSON.stringify({
            type: 'get-tokens'
        }))
    }
}

export function updateMaps(socket) {
    if (socket.value?.readyState === WebSocket.OPEN) {
        socket.value.send(JSON.stringify({
            type: 'get-maps'
        }))
    }
}

export function iniatateCombat(socket) {
    if (socket.value?.readyState === WebSocket.OPEN) {
        socket.value.send(JSON.stringify({
            type: 'start-iniative'
        }))
    }
}