from pydantic import BaseModel, ConfigDict, Field
from typing import Optional, Any
from sqlalchemy.dialects.postgresql import JSON
from datetime import datetime

class UserRegister(BaseModel):
    username: str
    password: str

class UserLogin(BaseModel):
    username: str
    password: str


class UserResponse(BaseModel):
    user_id: int
    username: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    username: Optional[str] = None


class UserCampaignCreate(BaseModel):
    title: str
    description: str

class UserCampaignDelete(BaseModel):
    title: str
    role: str

class UserCampaign(UserCampaignCreate):
    campaign_id: int
    owner_id: int
    invite_code: str
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)

class UserMaps(BaseModel):
    # name: str
    width: Optional[int] = None
    height: Optional[int] = None
    z_index: int
    fog_enabled: bool

class DeleteMaps(BaseModel):
    map_id: int
    session_id: int

class JoinCampaign(BaseModel):
    invite_code: str
    # joined_at: datetime

class CharacterBase(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    user_id: int
    name: str
    character_class: str | None = None
    level: int | None = 1
    max_hp: int | None = None
    current_hp: int | None = None
    sheet_data: dict[str, Any] = Field(default_factory=dict)
    created_at: datetime
    updated_at: datetime

class UserCharacter(CharacterBase):
    character_id: int

class UserNPC(CharacterBase):
    non_playable_character_id: int
    campaign_id: int

class CharacterDelete(BaseModel):
    character_id: int

class CharacterCreate(BaseModel):
    name: str
    character_class: str | None = None
    level: int = 1
    max_hp: int | None = None
    current_hp: int | None = None
    sheet_data: dict[str, Any] = Field(default_factory=dict)

class NPCCreate(CharacterCreate):
    campaign_id: int

class UserGenerateEncounter(BaseModel):
    num_players: int
    monster_type: list[str]
    num_enemies: int
    difficulty: str | None = "easy"
    strict: bool | None = False

class Token(BaseModel):
    session_id: int
    token_id: int

class Sess(BaseModel):
    session_id: int


class TokenCreate(Token):
    token_id: Optional[int] = None
    character_id: int | None = None
    non_playable_character_id: int | None = None
    monster_id: int | None = None
    character_name: str | None = None
    npc_name: str | None = None
    monster_name: str | None = None
    x: float
    y: float
    current_hp: int | None = None
    max_hp: int | None = None
    image_path: str | None = None
    visible: bool
    color: str | None = 'green'

class SessionUpdate(BaseModel):
    is_active: bool