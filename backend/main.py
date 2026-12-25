from fastapi import FastAPI, Depends, UploadFile, Form, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from sqlalchemy import text
from sqlalchemy.orm import Session
from websocket_routes import persist_websocket_updates, router as websocket_router 

from database import Base, engine, get_db

import asyncio
import schemas
import auth
import crud
import random_encounter_generator

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"]
)

app.include_router(websocket_router)
@app.on_event("startup")
async def startup_event():
    asyncio.create_task(persist_websocket_updates())


app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")

# Create the database tables defined by SQLAlchemy models
Base.metadata.create_all(bind=engine)

# Define a simple route to test the API - Hello World
@app.get("/")
def read_root():
    """ Returns a string """
    return "Welcome to The Adventurer's Guild Table"

# POST routes

@app.post("/register/")
def register_user(user: schemas.UserRegister, db: Session = Depends(get_db)):
    """ Registers a user, then redirects to the login page """
    existing_user = crud.get_user(db, user.username)
    if existing_user:
        raise HTTPException(409, "Username already exists")
        # return {"error": "Username already exists"}
    hashed_password = auth.hash_password(user.password)
    new_user = crud.create_user(db, schemas.UserRegister(username=user.username, password=hashed_password))
    return new_user


@app.post("/login/")
def login_user(user: schemas.UserLogin, db: Session = Depends(get_db)):
    """ Log user into their accounts, redirects user to the campaign dashboard """
    db_user = crud.get_user(db, user.username)

    if not db_user or not auth.verify_password(user.password, db_user.password_hash):
        raise HTTPException(401, "Invalid username or password")
        # return {"error": "Invalid username or password"}
    
    token = auth.create_access_token(data={"sub": db_user.username})
    return {"message": "Login successful", "token": token, "username": db_user.username, "redirectUrl": "/campaign-dashboard"}


@app.post("/create-campaign/")
def create_campaign(campaign: schemas.UserCampaignCreate, username=Depends(auth.get_current_user), db: Session = Depends(get_db)):
    """ Creates a new campaign (if title is not taken) and returns it """
    user = crud.get_user(db, username)

    if user is None:
        raise HTTPException(404, "User not found")
        # return {"error": "User not found"}

    existing_campaign = crud.get_campaign(db, campaign.title)
    if existing_campaign:
        return {"error": "Title already exists"}
    
    new_campaign = crud.create_campaign(db, schemas.UserCampaignCreate(title=campaign.title, description=campaign.description), user_id=user.user_id)

    return new_campaign

# @app.post("/{campaign_id}/upload-map/")
# async def upload_map(campaign_id: int, map_file: UploadFile, username=Depends(auth.get_current_user), db: Session = Depends(get_db)):
#     """ Uploads a map from a user, binded to a campaign """
#     user = crud.get_user(db, username)
#     if user is None:
#         return {"error": "User not found", "redirectUrl": "/login"}

#     return crud.upload_map(db, campaign_id, user.user_id, map_file)

@app.post("/{campaign_id}/upload-map/")
async def upload_map(campaign_id: int, map_file: UploadFile, width: int=Form(...), height: int=Form(...), z_index: int=Form(...), fog_enabled: bool=Form(...), username=Depends(auth.get_current_user), db: Session = Depends(get_db)):
    """ Uploads a map from a user, binded to a campaign """
    user = crud.get_user(db, username)
    if user is None:
        return {"error": "User not found", "redirectUrl": "/login"}

    return crud.upload_map(db, campaign_id, user.user_id, map_file, width, height, z_index, fog_enabled)

@app.post("/campaign/join-campaign/")
def add_player(campaign: schemas.JoinCampaign, username=Depends(auth.get_current_user), db: Session = Depends(get_db)):
    """ Gives player permission for a campaign, and redirects them to the campaign """
    user = crud.get_user(db, username)
    if user is None:
        return {"error": "User not found", "redirectUrl": "/login"}

    player = crud.add_player(db, user.user_id, campaign.invite_code)
    if player is None:
        return {"error": "Invalid invite code"}

    return {"redirectUrl": f"/campaign/{player.campaign_id}"}

@app.post("/create-character", response_model=schemas.UserCharacter)
def create_character(character: schemas.CharacterCreate, username=Depends(auth.get_current_user), db: Session = Depends(get_db)):
    user = crud.get_user(db, username)

    if user is None:
        raise HTTPException(status_code=404, detail="User not found")

    new_character = crud.create_character(db, character, user.user_id)

    if new_character is None:
        raise HTTPException(status_code=400, detail="Character not created")

    return new_character

@app.post("/create-npc", response_model=schemas.UserNPC)
def create_npc(character: schemas.NPCCreate, username=Depends(auth.get_current_user), db: Session = Depends(get_db)):
    user = crud.get_user(db, username)

    if user is None:
        raise HTTPException(status_code=404, detail="User not found")

    new_npc = crud.create_npc(db, character, user.user_id)

    if new_npc is None:
        raise HTTPException(status_code=400, detail="NPC not created")

    return new_npc

@app.post("/create-token")
def create_token(token: schemas.TokenCreate, username=Depends(auth.get_current_user), db: Session = Depends(get_db)):
    user = crud.get_user(db, username)
    if user is None:
        return {"error": "User not found", "redirectUrl": "/login"}

    return crud.add_character_token(db, token)

@app.post("/create-tokens")
def create_tokens(tokens: list[schemas.TokenCreate], username=Depends(auth.get_current_user), db: Session = Depends(get_db)):
    user = crud.get_user(db, username)
    if user is None:
        return {"error": "User not found", "redirectUrl": "/login"}

    return crud.add_enemy_tokens(db, tokens)

@app.post("/campaign/{campaign_id}/create-session")
def create_session(campaign_id: int, username=Depends(auth.get_current_user), db: Session = Depends(get_db)):
    return crud.create_session(db, campaign_id)


# GET routes

@app.get("/campaign-dashboard/")
def get_campaigns(username=Depends(auth.get_current_user), db: Session = Depends(get_db)):
    """ Returns all campaigns from a user to display on the campaign dashboard """
    user = crud.get_user(db, username)
    if user is None:
        raise HTTPException(404, "User not found")
        # return {"error": "User not found"}

    campaigns = crud.get_campaigns(db, user.user_id)
    return {
        "owned_campaigns": [
            {
                "campaign_id": campaign.campaign_id,
                "title": campaign.title,
                "description": campaign.description,
                "created_at": campaign.created_at,
                "updated_at": campaign.updated_at,
                "invite_code": campaign.invite_code,
                "session_id": session_id,
                "role": 'DUNGEON MASTER'
            }
            for campaign, session_id in campaigns[0]
        ],
        "joined_campaigns": [
            {
                "campaign_id": campaign.campaign_id,
                "title": campaign.title,
                "description": campaign.description,
                "created_at": campaign.created_at,
                "updated_at": campaign.updated_at,
                "invite_code": campaign.invite_code,
                "session_id": session_id,
                "role": "PLAYER"
            }
            for campaign, session_id in campaigns[1]
        ]
    }

@app.post("/campaign/{campaign_id}/start-session")
def update_session(campaign_id: int, sess: schemas.SessionUpdate, db: Session = Depends(get_db)):
    return crud.update_session(db, campaign_id, sess)

@app.get("/campaign/{campaign_id}/")
def get_campaign(campaign_id: int, username=Depends(auth.get_current_user), db: Session = Depends(get_db)):
    """ Gets content of a specific campaign that a users opens up """
    user = crud.get_user(db, username)
    if user is None:
        return {"error": "User not found"}

    campaign = crud.get_campaign_by_id(db, campaign_id)
    if campaign is None:
        return {"error": "Campaign not found"}

    return campaign

@app.get("/campaign/{campaign_id}/get-session")
def get_session(campaign_id: int, db: Session = Depends(get_db)):
    return crud.get_session(db, campaign_id)

@app.get("/campaign/{campaign_id}/validate/")
def validate_campaign_access(campaign_id: int, db: Session = Depends(get_db), username=Depends(auth.get_current_user)):
    """ Validates users to see if they have access to the campaign """
    user = crud.get_user(db, username)
    if user is None:
        return {"error": "User not found", "redirectUrl": "/login"}

    valid =  crud.validate_campaign_member(db, campaign_id, user.user_id)
    if valid is False:
        return {"error": "You do not have permission to this campaign", "redirectUrl": "/campaign-dashboard"}

    return {"redirectUrl": "/campaign/{campaign_id}"}


@app.get("/campaign/{campaign_id}/get-map/")
async def get_map(campaign_id: int, username=Depends(auth.get_current_user), db: Session = Depends(get_db)):
    user = crud.get_user(db, username)
    if user is None:
        return {"error": "User not found", "redirectUrl": "/login"}

    map_obj =  crud.get_latest_map(db, campaign_id)
    if map_obj is None:
        return {"error": "No maps, defaults"}

    return FileResponse(map_obj.file_path)


@app.post("/campaign/{campaign_id}/generate-encounter/")
def generate_encounter(campaign_id: int, reg: schemas.UserGenerateEncounter, username=Depends(auth.get_current_user), db: Session = Depends(get_db)):
    """ Generates a generic encounter on a small sample size """
    user = crud.get_user(db, username)
    if user is None:
        return {"error": "User not found", "redirectUrl": "/login"}

    # avg_char_level = crud.get_avg_player_level(campaign_id)

    init_encounter = crud.get_monsters(db, reg.monster_type) # does not find any humanoids

    if init_encounter is None:
        raise HTTPException(200, detail="Encounter failed")
        # return {"error": "Encounter failed"}

    # return random_encounter_generator.simulated_annealing(init_encounter, 1.5, 0.85)
    return random_encounter_generator.simulated_annealing(init_encounter, reg, avg_level=3, temp=50.0, cooling_rate=0.98, temp_min=0.1)


@app.get("/characters")
def get_characters(username=Depends(auth.get_current_user), db: Session = Depends(get_db)):
    """ Gets all characters a user has created """
    user = crud.get_user(db, username)
    if user is None:
        return {"error": "User not found", "redirectUrl": "/login"}

    characters = crud.get_characters(db, user.user_id)
    if characters is None:
        return {"No characters"}

    return characters

@app.get("/npcs")
def get_npcs(username=Depends(auth.get_current_user), db: Session = Depends(get_db)):
    """ Gets all characters a user has created """
    user = crud.get_user(db, username)
    if user is None:
        raise HTTPException(401, detail="User not found")

    characters = crud.get_npcs(db, user.user_id)
    return characters or []

@app.post("/{campaign_id}/get-tokens")
def get_tokens(campaign_id: int, session_id: schemas.Sess, username=Depends(auth.get_current_user), db: Session = Depends(get_db)):
    return crud.get_tokens(db, session_id, campaign_id)

@app.get("/{campaign_id}/get-maps")
def get_maps(campaign_id: int, username=Depends(auth.get_current_user), db: Session = Depends(get_db)):
    user = crud.get_user(db, username)
    if user is None:
        return {"error": "User not found", "redirectUrl": "/login"}
    return crud.get_maps(db, campaign_id)

# Deletes

@app.post("/delete-campaign/{campaign_id}")
def delete_campaign(campaign_id: int, campaign: schemas.UserCampaignDelete, username=Depends(auth.get_current_user), db: Session = Depends(get_db)):
    """ Delete a campaign if user is DM || Removes membership is user is Player """
    user = crud.get_user(db, username)
    if user is None:
        return {"error": "User not found", "redirectUrl": "/login"}

    
    if campaign.role == 'DUNGEON MASTER':
        crud.delete_campaign(db, campaign_id, campaign.title)
    elif campaign.role == 'PLAYER':
        crud.remove_campaign(db, user, campaign_id, campaign.title)

# @app.post("/remove-campaign/{campaign_id}")
# def delete_joined_campaign(campaign_id: int, campaign: schemas.UserCampaignDelete, username=Depends(auth.get_current_user), db: Session = Depends(get_db)):
#     user = crud.get_user(db, username)
#     if user is None:
#         return {"error": "User not found", "redirectUrl": "/login"}

#     crud.remove_campaign(db, user, campaign_id, campaign.title)

@app.post("/delete-character")
def delete_character(character: schemas.CharacterDelete, username=Depends(auth.get_current_user), db: Session = Depends(get_db)):
    """ Delete given character """
    user = crud.get_user(db, username)
    if user is None:
        return {"error": "User not found", "redirectUrl": "/login"}
    
    crud.delete_character(db, character.character_id)

@app.post("/campaign/{campaign_id}/delete-token")
def delete_token(campaign_id: int, token: schemas.Token, username=Depends(auth.get_current_user), db: Session = Depends(get_db)):
    """ Delete given token from a campaign """
    user = crud.get_user(db, username)
    if user is None:
        return {"error": "User not found", "redirectUrl": "/login"}
    
    crud.delete_token(db, campaign_id, token)


@app.post("/campaign/{campaign_id}/delete-map")
def delete_map(campaign_id: int, map: schemas.DeleteMaps, username=Depends(auth.get_current_user), db: Session = Depends(get_db)):
    user = crud.get_user(db, username)
    if user is None:
        return {"error": "User not found", "redirectUrl": "/login"}
    
    crud.delete_map(db, campaign_id, map)

# Updates

@app.post("/update-character/{character_id}", response_model=schemas.UserCharacter)
def update_character(character_id: int, character: schemas.CharacterCreate, username=Depends(auth.get_current_user), db: Session = Depends(get_db)):
    user = crud.get_user(db, username)

    if user is None:
        raise HTTPException(status_code=404, detail="User not found")

    updated = crud.update_character(db, character_id, character, user.user_id)

    if updated is None:
        raise HTTPException(status_code=404, detail="Character not found")

    return updated

@app.post("/update-npc/{non_playable_character_id}", response_model=schemas.UserNPC)
def update_npc(non_playable_character_id: int, character: schemas.UserNPC, username=Depends(auth.get_current_user), db: Session = Depends(get_db)):
    user = crud.get_user(db, username)

    if user is None:
        raise HTTPException(status_code=404, detail="User not found")

    updated = crud.update_npc(db, non_playable_character_id, character, user.user_id)

    if updated is None:
        raise HTTPException(status_code=404, detail="Character not found")

    return updated