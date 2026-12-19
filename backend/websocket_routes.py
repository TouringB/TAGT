from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends
from fastapi.responses import HTMLResponse
from sqlalchemy.orm import Session
from database import get_db, SessionLocal
import asyncio
import crud
import json
import auth


# code is from: https://fastapi.tiangolo.com/advanced/websockets/?utm_source=chatgpt.com#handling-disconnections-and-multiple-clients

router = APIRouter()

pending_token_updates = {}
pending_map_updates = {}
pending_chat_messages = []

class ConnectionManager:
    def __init__(self):
        self.active_connections: dict[int, dict[str, WebSocket]] = {}

    async def connect(self, websocket: WebSocket, username: str, session_id: int):
        await websocket.accept()

        if session_id not in self.active_connections:
            self.active_connections[session_id] = {}

        self.active_connections[session_id][username] = websocket

        await self.broadcast_active_users(session_id)

    def disconnect(self, websocket: WebSocket, username: str, session_id: int):
        campaign = self.active_connections.get(session_id, {})

        if campaign.get(username) is websocket:
            del campaign[username]

        if not campaign and session_id in self.active_connections:
            del self.active_connections[session_id]


    # async def broadcast(self, message: str, campaign_id: int):
    #     for connection in list(self.active_connections.get(campaign_id, {}).values()):
    #         await connection.send_text(message)

    #     pending_chat_messages.append(message)
    async def broadcast(self, message: str, session_id: int, user):
            for connection in list(self.active_connections.get(session_id, {}).values()):
                await connection.send_text(message)
    
            pending_chat_messages.append({"session_id": session_id, "user_id": user.user_id, "message": message})

    async def broadcast_active_users(self, session_id: int):
        campaign = self.active_connections.get(session_id, {})
        payload = json.dumps({
                    "type": "active_users",
                    "count": len(campaign)
                })

        for connection in list(campaign.values()):
            try:
                await connection.send_text(payload)
            except Exception:
                pass

    async def broadcast_token_movement(self, message: str, session_id: int):
        campaign = self.active_connections.get(session_id, {})
        pending_token_updates[(session_id, message.get("token_id"))] = {
            "x": message.get("x"),
            "y": message.get("y"),
            "visible": message.get("visibility")
        }
        payload = json.dumps({
                    "type": "movement",
                    "session_id": session_id,
                    "token_id": message.get("token_id"),
                    "x": message.get("x"),
                    "y": message.get("y"),
                    "visibility": message.get("visibility")
                })


        for connection in list(campaign.values()):
            try:
                await connection.send_text(payload)
            except Exception:
                pass

    async def broadcast_token_visibility(self, message: str, session_id: int):
            campaign = self.active_connections.get(session_id, {})
            pending_token_updates[(session_id, message.get("token_id"))] = {
                "x": message.get("x"),
                "y": message.get("y"),
                "visible": message.get("visibility")
            }
            payload = json.dumps({
                        "type": "visibility",
                        "session_id": session_id,
                        "token_id": message.get("token_id"),
                        "x": message.get("x"),
                        "y": message.get("y"),
                        "visibility": message.get("visibility")
                    })
    
    
            for connection in list(campaign.values()):
                try:
                    await connection.send_text(payload)
                except Exception:
                    pass

    async def broadcast_map_movement(self, message: str, session_id: int):
            campaign = self.active_connections.get(session_id, {})
            # print("HELLO BURGERBABIES")
            pending_map_updates[(session_id, message.get("map_id"))] = {
                "x": message.get("x"),
                "y": message.get("y"),
                "width": message.get("width"),
                "height": message.get("height")
            }
            payload = json.dumps({
                        "type": "map-movement",
                        "session_id": session_id,
                        "map_id": message.get("map_id"),
                        "width": message.get("width"),
                        "height": message.get("height"),
                        "x": message.get("x"),
                        "y": message.get("y")
                    })
    
            for connection in list(campaign.values()):
                try:
                    await connection.send_text(payload)
                except Exception:
                    pass

    async def broadcast_dice_roll(self, message: dict, session_id: int, username: str, user):
        campaign = self.active_connections.get(session_id, {})
        pending_chat_messages.append({"session_id": session_id, "user_id": user.user_id, "message": json.dumps(message)})

        payload = json.dumps({
            "type": "dice-roll",
            "session_id": session_id,
            "user_id": user.user_id,
            "notation": message.get("notation"),
            "total": message.get("total"),
        })

        for connection in list(campaign.values()):
            try:
                await connection.send_text(payload)
            except Exception as e:
                print("Dice broadcast error:", e)

    async def broadcast_updates(self, message: dict, session_id: int, sender: WebSocket):
        campaign = self.active_connections.get(session_id, {})

        payload = json.dumps(message)

        for connection in list(campaign.values()):
            if connection != sender:
                try:
                    await connection.send_text(payload)
                except Exception as e:
                    print("Update broadcast error:", e)

        

manager = ConnectionManager()

@router.websocket("/ws/{session_id}/{username}")
async def websocket_endpoint(websocket: WebSocket, session_id: int, username: str, db=Depends(get_db)):
    user = crud.get_user(db=db, username=username)
    print(f"Userhere: {username}")
    print(f"[WS] Connecting: {username}, session {session_id}")

    user = crud.get_user(db=db, username=username)
    await manager.connect(websocket, username, session_id)

    print("[WS] Connected successfully")

    try:
        print("[WS] Fetching chat history...")

        history = crud.get_session_messages(db, session_id)

        messages = [
            json.loads(chat.message)
            for chat in history
        ]

        await websocket.send_text(json.dumps({
            "type": "chat-history",
            "messages": messages
        }))

        print("[WS] History sent")

        while True:
            data = json.loads(await websocket.receive_text())
            if (data.get("type") == "message"):
                await manager.broadcast(json.dumps({"username": data["username"], "text": data["text"]}), session_id, user)
            elif (data.get("type") == "movement"):
                await manager.broadcast_token_movement(data, session_id)
            elif (data.get("type") == "visibility"):
                await manager.broadcast_token_visibility(data, session_id)
            elif (data.get("type") == "map-movement"):
                await manager.broadcast_map_movement(data, session_id)
            elif (data.get("type") == "resize-map"):
                await manager.broadcast_map_movement(data, session_id)
            elif (data.get("type") == "dice-roll"):
                await manager.broadcast_dice_roll(data, session_id, username, user)
            elif data.get("type") in ["get-tokens", "get-maps", "session-update"]:
                await manager.broadcast_updates(data, session_id, websocket)
                    

    except WebSocketDisconnect:
        manager.disconnect(websocket, username, session_id)
        await manager.broadcast(json.dumps({"username": username, "text": " has left the chat"}), session_id, user)
        await manager.broadcast_active_users(session_id)


async def persist_websocket_updates():
    while True:
        await asyncio.sleep(1)

        token_updates = pending_token_updates.copy()
        map_updates = pending_map_updates.copy()
        chat_messages = pending_chat_messages.copy()

        pending_token_updates.clear()
        pending_map_updates.clear()
        pending_chat_messages.clear()

        if not token_updates and not chat_messages and not map_updates:
            continue

        db = SessionLocal()

        try:
            for (session_id, token_id), position in token_updates.items():
                crud.update_token(db, session_id, token_id, position["x"], position["y"], position["visible"])

            for chat in chat_messages:
                crud.update_messages(db, chat["session_id"], chat["user_id"], [chat["message"]]) # this one!!

            for (session_id, map_id), position in map_updates.items():
                crud.update_map(db, session_id, map_id, position["width"], position["height"], position["x"], position["y"])

            db.commit()


        except Exception as e:
            print("Persistance error from websockets", repr(e))
            db.rollback()
            # Requeue failed updates so they aren't lost.
            pending_token_updates.update(token_updates)
            pending_map_updates.update(map_updates)
            pending_chat_messages.extend(chat_messages)

        finally:
            db.close()