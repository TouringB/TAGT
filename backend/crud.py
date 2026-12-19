from sqlalchemy import select
from sqlalchemy.orm import Session
from fastapi import UploadFile
from pathlib import Path
from datetime import datetime
import models
import schemas
import string
import secrets

UPLOAD_DIR = Path("uploads/maps")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

def create_user(db: Session, user: schemas.UserRegister):
    """ Creates a user into the database """
    hashed_password = user.password

    db_user = models.User(username=user.username, password_hash=hashed_password)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user


def create_campaign(db: Session, campaign: schemas.UserCampaignCreate, user_id: int):
    """Creates a campaign for a specific user."""
    invite_code = generate_invite_code()

    db_campaign = models.Campaigns(owner_id=user_id, title=campaign.title, description=campaign.description, invite_code=invite_code)

    db.add(db_campaign)
    db.flush()

    dm = models.CampaignMembers(campaign_id=db_campaign.campaign_id, user_id=user_id, role="DUNGEON MASTER")

    db.add(dm)

    create_session(db, db_campaign.campaign_id)
    db.commit()
    db.refresh(db_campaign)

    return db_campaign

def create_character(db: Session, character: schemas.CharacterCreate, user_id: int):
    """ Creates a character for a user """
    db_character = models.Character(
        user_id=user_id,
        name=character.name,
        character_class=character.character_class,
        level=character.level,
        max_hp=character.max_hp,
        current_hp=character.current_hp,
        sheet_data=character.sheet_data
    )

    db.add(db_character)
    db.commit()
    db.refresh(db_character)

    return db_character

def create_npc(db: Session, character: schemas.NPCCreate, user_id: int):
    """ Creates a character for a user """
    db_character = models.NonPlayableCharacters(
        user_id=user_id,
        campaign_id=character.campaign_id,
        name=character.name,
        character_class=character.character_class,
        level=character.level,
        max_hp=character.max_hp,
        current_hp=character.current_hp,
        sheet_data=character.sheet_data
    )

    db.add(db_character)
    db.commit()
    db.refresh(db_character)

    return db_character

# def upload_map(db: Session, campaign_id: int, user_id: int, map_file: UploadFile):
#     """ Uploads a map to a particular campaign """
#     campaign = db.query(models.Campaigns).filter(models.Campaigns.campaign_id == campaign_id, models.Campaigns.owner_id == user_id).first()
#     if campaign is None:
#         return None

#     filename = map_file.filename

#     file_path = UPLOAD_DIR / filename

#     with file_path.open("wb") as buffer:
#         content = map_file.file.read()
#         buffer.write(content)

#     new_map = models.Maps(
#         campaign_id=campaign_id,
#         name=filename,
#         file_path=str(file_path),
#     )
    
#     db.add(new_map)
#     db.commit()
#     db.refresh(new_map)

#     return new_map

def upload_map(db: Session, campaign_id: int, user_id: int, map_file: UploadFile, width: int, height: int, z_index: int, fog_enabled: bool):
    """ Uploads a map to a particular campaign """
    campaign = db.query(models.Campaigns).filter(models.Campaigns.campaign_id == campaign_id, models.Campaigns.owner_id == user_id).first()
    if campaign is None:
        return None

    filename = map_file.filename

    file_path = UPLOAD_DIR / filename

    with file_path.open("wb") as buffer:
        content = map_file.file.read()
        buffer.write(content)

    new_map = models.Maps(
        campaign_id=campaign_id,
        name=filename,
        file_path=str(file_path),
        width=width,
        height=height,
        z_index=z_index,
        fog_enabled=fog_enabled
    )
    
    db.add(new_map)
    db.commit()
    db.refresh(new_map)

    return new_map

    # map_id: Mapped[int] = mapped_column(primary_key=True)
    # campaign_id: Mapped[int] = mapped_column(ForeignKey("campaigns.campaign_id", ondelete="CASCADE"), nullable=False)
    # name: Mapped[str] = mapped_column(String(100), nullable=False)
    # file_path: Mapped[str] = mapped_column(String(255), nullable=False)
    # width: Mapped[int | None] = mapped_column()
    # height: Mapped[int | None] = mapped_column()
    # created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    # updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    # z_index: Mapped[int] = mapped_column()
    # fog_enabled: Mapped[bool] = mapped_column()

def add_player(db: Session, user_id: int, invite_code: str):
    """ Verifies campaign and invite code, then gives player permission to join """
    campaign = db.query(models.Campaigns).filter(models.Campaigns.invite_code == invite_code).first()
    if campaign is None:
        return

    existing_user = db.query(db.query(models.CampaignMembers).filter(
        models.CampaignMembers.campaign_id == campaign.campaign_id, models.CampaignMembers.user_id == user_id).exists()
    ).scalar()

    if not existing_user:
        player = models.CampaignMembers(campaign_id=campaign.campaign_id, user_id=user_id, role="PLAYER")
        db.add(player)
        db.commit()
        db.refresh(player)
        return player

    return campaign # Returns the id so it still redirects

def add_character_token(db: Session, token: schemas.TokenCreate):
    new_token = models.Tokens(session_id=token.session_id, character_id=token.character_id, x=token.x, y=token.y, visible=token.visible, character_name=token.character_name, current_hp=token.current_hp, max_hp=token.max_hp, color=token.color)

    if new_token is None:
        return

    db.add(new_token)
    db.commit()
    db.refresh(new_token)
    return new_token

def add_enemy_tokens(db: Session, tokens: list[schemas.TokenCreate]):

    new_tokens = [
        models.Tokens(**token.model_dump())
        for token in tokens
    ]

    db.add_all(new_tokens)
    db.commit()

    for token in new_tokens:
        db.refresh(token)

    return new_tokens

def add_npc_token(db: Session, token: schemas.TokenCreate):
    new_token = models.NonPlayableCharacters(session_id=token.session_id, non_playable_character_id=token.non_playable_character_id, x=token.x, y=token.y, visible=token.visible )

    if new_token is None:
        return

    db.add(new_token)
    db.commit()
    db.refresh(new_token)
    return new_token

def create_session(db: Session, campaign_id):
    new_session = models.CampaignSessions(campaign_id=campaign_id, session_number=1)

    if new_session is None:
        return
    db.add(new_session)
    db.flush()
    return new_session

def update_session(db: Session, campaign_id: int, sess: schemas.SessionUpdate):
    print(campaign_id)
    curr_sess = (db.query(models.CampaignSessions).filter(models.CampaignSessions.campaign_id == campaign_id).first())
    print("I DO REACH UPDATE", curr_sess)
    if curr_sess and not sess.is_active:
        print("NOOOOO: ", sess.is_active)
        curr_sess.started_at = datetime.now()
        curr_sess.session_number += 1
        curr_sess.status = 'ACTIVE'
    elif curr_sess and sess.is_active:
        print("HELLLL: ", sess.is_active)
        curr_sess.ended_at = datetime.now()
        curr_sess.status = 'PLANNED'

    db.commit()
    db.refresh(curr_sess)

    return curr_sess
    

def update_token(db: Session, session_id: int, token_id: int, x: int, y: int, visible: bool):
    tokens = (db.query(models.Tokens).join(
        models.CampaignSessions, models.Tokens.session_id == models.CampaignSessions.session_id).filter(
            models.Tokens.session_id == session_id).all())

    for token in tokens:
        if token.token_id == token_id:
            token.x = x
            token.y = y
            token.visible = visible

    # db.commit()

def update_messages(db: Session, session_id: int, user_id: int, messages: list[str]):
    for m in messages:
        message = models.Chats(
            session_id=session_id,
            user_id=user_id,
            message=m
        )
        db.add(message)
    # db.commit()


def update_map(db: Session, session_id: int, map_id: int, width: float, height: float, x: float, y: float):
    maps = (
        db.query(models.Maps)
        .join(models.Campaigns, models.Maps.campaign_id == models.Campaigns.campaign_id)
        .join(models.CampaignSessions, models.Campaigns.campaign_id == models.CampaignSessions.campaign_id)
        .where(models.CampaignSessions.session_id == session_id)
        .all()
    )
    for map in maps:
        print(map.map_id)
        if map.map_id == map_id:
            map.width = width
            map.height = height
            map.x = x
            map.y = y

    # db.commit()      

def update_character(db: Session, character_id: int, character: schemas.CharacterCreate, user_id):
    char = db.query(models.Character).filter(
        models.Character.character_id == character_id, models.Character.user_id == user_id).first()
    
    char.name=character.name
    char.character_class=character.character_class
    char.level=character.level
    char.max_hp=character.max_hp
    char.current_hp=character.current_hp
    char.sheet_data=character.sheet_data

    db.commit()
    db.refresh(char)

    return char

def update_npc(db: Session, non_playable_character_id: int, character: schemas.UserNPC, user_id):
    char = db.query(models.NonPlayableCharacters).filter(
        models.NonPlayableCharacters.non_playable_character_id == non_playable_character_id, models.NonPlayableCharacters.user_id == user_id).first()
    
    char.name=character.name
    char.campaign_id=character.campaign_id
    char.character_class=character.character_class
    char.level=character.level
    char.max_hp=character.max_hp
    char.current_hp=character.current_hp
    char.sheet_data=character.sheet_data

    db.commit()
    db.refresh(char)

    return char


def get_user(db: Session, username: str):
    """ Finds user based on username """
    return db.query(models.User).filter(models.User.username == username).first()

def get_campaign(db: Session, title: str):
    """ Gets the campaign with matching title """
    return db.query(models.Campaigns).filter(models.Campaigns.title == title).first()

def get_campaign_by_invite_code(db: Session, invite_code: str):
    """ Gets the campaign id for the user to be redirected to the proper page """
    return db.query(models.Campaigns).filter(models.Campaigns.invite_code == invite_code).first()

def get_campaigns(db: Session, user_id: int):
    """Gets all campaigns that the user owns or has joined."""

    owned_campaigns = (
        db.query(models.Campaigns, models.CampaignSessions.session_id)
        .join(
            models.CampaignSessions,
            models.CampaignSessions.campaign_id == models.Campaigns.campaign_id
        )
        .filter(models.Campaigns.owner_id == user_id)
        .all()
    )

    joined_campaigns = (
        db.query(models.Campaigns, models.CampaignSessions.session_id)
        .join(
            models.CampaignMembers,
            models.Campaigns.campaign_id == models.CampaignMembers.campaign_id
        )
        .join(
            models.CampaignSessions,
            models.CampaignSessions.campaign_id == models.Campaigns.campaign_id
        )
        .filter(
            models.CampaignMembers.user_id == user_id,
            models.CampaignMembers.role == "PLAYER"
        )
        .all()
    )

    return owned_campaigns, joined_campaigns

# def get_campaign_role(db: Session, campaign_id: int, user):
#     role = select(models.CampaignMembers.role).where(models.CampaignMembers.campaign_id == campaign_id, models.CampaignMembers.user_id == user.user_id)
#     return db.scalar(role)

def get_latest_map(db: Session, campaign_id: int):
    """ Gets the maps that are connected to a specific campaign """
    return db.query(models.Maps).filter(
        models.Maps.campaign_id == campaign_id).order_by(
            models.Maps.created_at.desc(), models.Maps.map_id.desc()).first()

def get_maps(db: Session, campaign_id: int):
    return db.query(models.Maps).filter(models.Maps.campaign_id == campaign_id).all()

def get_characters(db: Session, user_id: int):
    """ Returns all characters a user has created """
    # print("I reach here")
    return db.query(models.Character).filter(models.Character.user_id == user_id).all()

def get_npcs(db: Session, user_id: int):
    """ Returns all characters a user has created """
    # print("I reach here")
    return db.query(models.NonPlayableCharacters).filter(models.NonPlayableCharacters.user_id == user_id).all()

def get_session_messages(db: Session, session_id: int):
    """Returns all messages for a session"""
    return db.query(models.Chats).filter(models.Chats.session_id == session_id).all()

def get_session(db: Session, campaign_id: int):
    return db.query(models.CampaignSessions).filter(models.CampaignSessions.campaign_id == campaign_id).first()

# Should i use a schema for a campaign member for verification??
# def validate_campaign_member(db: Session, campaign_id: int, campaign_member_id: int):
#     """ Validates a user, returns a bool if they are in the campaign """
#     return db.query(models.Campaigns).filter(
#         models.Campaigns.campaign_member_id == campaign_member_id, models.Campaigns.campaign_id == campaign_id).exists().scalar()

def validate_campaign_member(db: Session, campaign_id: int, user_id: int):
    """ Checks CamapaignMembers for a matching credentials, returns true or false """
    return db.query(models.CampaignMembers).filter(
        models.CampaignMembers.campaign_id == campaign_id, models.CampaignMembers.user_id == user_id
    ).exists().scalar()

def get_monsters(db: Session, monster_type: list[str] | None = None):
    query = db.query(models.Monsters)

    if monster_type:
        query = query.filter(
            models.Monsters.monster_type.in_(monster_type)
        )

    return query.all()

def get_campaign_by_id(db: Session, campaign_id: int):
    return db.query(models.Campaigns).filter(models.Campaigns.campaign_id == campaign_id).first()

def get_tokens(db: Session, session_id: schemas.Token, campaign_id: int):
    # return db.query(models.Tokens).where(models.Tokens.campaign_id == campaign_id).all()

    return db.query(models.Tokens).join(models.CampaignSessions).where(
        models.Tokens.session_id == session_id.session_id, models.CampaignSessions.campaign_id == campaign_id).all()


# Delete

def delete_campaign(db: Session, campaign_id: int, title: str):
    campaign = db.query(models.Campaigns).filter(models.Campaigns.campaign_id == campaign_id).first()
    if campaign is None:
        return {"error": "No campaign found"}

    if (campaign.title == title):
        db.delete(campaign)
        db.commit()

def remove_campaign(db: Session, user, campaign_id: int, title: str):
    membership = db.query(models.CampaignMembers).filter(
        models.CampaignMembers.user_id == user.user_id, models.CampaignMembers.campaign_id == campaign_id).first()
    if membership is None:
        return {"error": "No member found"}
    db.delete(membership)
    db.commit()

def delete_character(db: Session, character_id: int):
    character = db.query(models.Character).filter(models.Character.character_id == character_id).first()
    if character is None:
        return {"error": "No character found"}

    db.delete(character)
    db.commit()

def delete_token(db: Session, campaign_id: int, token: schemas.Token):
    t = db.query(models.Tokens).where(models.Tokens.session_id == token.session_id, models.CampaignSessions.campaign_id == campaign_id, models.Tokens.token_id == token.token_id).first()

    db.delete(t)
    db.commit()

def delete_map(db: Session, campaign_id: int, map: schemas.DeleteMaps):
    m = db.query(models.Maps).filter(models.Maps.campaign_id == campaign_id, models.Maps.map_id == map.map_id).first()

    db.delete(m)
    db.commit()
    
def generate_invite_code(length=8):
    """ Generates a unique invite code for each campaign """
    characters = string.ascii_uppercase + string.digits

    return ''.join(
        secrets.choice(characters)
        for _ in range(length)
    )