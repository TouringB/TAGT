#from typing import List, Optional
from sqlalchemy import String, JSON, DateTime, func, ForeignKey, Text, UniqueConstraint, CheckConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from datetime import datetime
from database import Base

# I had ChatGPT generate these based on the sql schema
class User(Base):
    __tablename__ = "users"

    user_id: Mapped[int] = mapped_column(primary_key=True) 
    username: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)


class Campaigns(Base):
    __tablename__ = "campaigns"

    members = relationship(
        "CampaignMembers",
        cascade="all, delete-orphan",
        passive_deletes=True
    )
    maps = relationship(
        "Maps",
        cascade="all, delete-orphan",
        passive_deletes=True
    )
    sessions = relationship(
        "CampaignSessions",
        cascade="all, delete-orphan",
        passive_deletes=True
    )
    npcs = relationship(
        "NonPlayableCharacters",
        cascade="all, delete-orphan",
        passive_deletes=True
    )
    # CampaignMembers, Maps, CampaignSession, NonPlayableCharacters

    campaign_id: Mapped[int] = mapped_column(primary_key=True)
    owner_id: Mapped[int] = mapped_column(ForeignKey("users.user_id"))
    title: Mapped[str] = mapped_column(String(63), nullable=False)
    description: Mapped[str] = mapped_column(String(255))
    invite_code: Mapped[str] = mapped_column(String(20), unique=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)


class CampaignMembers(Base):
    __tablename__ = "campaign_members"

    __table_args__ = (
        UniqueConstraint("campaign_id", "user_id"),
    )

    campaign_member_id: Mapped[int] = mapped_column(primary_key=True)
    campaign_id: Mapped[int] = mapped_column(ForeignKey("campaigns.campaign_id", ondelete="CASCADE"), nullable=False)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.user_id"), nullable=False)
    role: Mapped[str] = mapped_column(String(20), nullable=False, default="PLAYER")
    joined_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)

class Character(Base):
    __tablename__ = "characters"

    character_id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.user_id"), nullable=False)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    character_class: Mapped[str | None] = mapped_column(String(50)) # rename the sql to have character_class
    level: Mapped[int] = mapped_column(nullable=False, default=1)
    max_hp: Mapped[int | None] = mapped_column()
    current_hp: Mapped[int | None] = mapped_column()
    sheet_data: Mapped[dict | None] = mapped_column(JSON)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)

class Maps(Base):
    __tablename__ = "maps"

    map_id: Mapped[int] = mapped_column(primary_key=True)
    campaign_id: Mapped[int] = mapped_column(ForeignKey("campaigns.campaign_id", ondelete="CASCADE"), nullable=False)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    file_path: Mapped[str] = mapped_column(String(255), nullable=False)
    width: Mapped[int | None] = mapped_column()
    height: Mapped[int | None] = mapped_column()
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    z_index: Mapped[int] = mapped_column()
    fog_enabled: Mapped[bool] = mapped_column()
    x: Mapped[float] = mapped_column()
    y: Mapped[float] = mapped_column()

class CampaignSessions(Base):
    __tablename__ = "sessions"

    tokens = relationship(
        "Tokens",
        cascade="all, delete-orphan",
        passive_deletes=True
    )
    chats = relationship(
        "Chats",
        cascade="all, delete-orphan",
        passive_deletes=True
    )

    session_id: Mapped[int] = mapped_column(primary_key=True)
    campaign_id: Mapped[int] = mapped_column(ForeignKey("campaigns.campaign_id", ondelete="CASCADE"), nullable=False)
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="PLANNED")
    session_number: Mapped[int] = mapped_column(nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    started_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    ended_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

class NonPlayableCharacters(Base):
    __tablename__ = "non_playable_characters"

    non_playable_character_id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.user_id"), nullable=False)
    campaign_id: Mapped[int] = mapped_column(ForeignKey("campaigns.campaign_id", ondelete="CASCADE"), nullable=False)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    character_class: Mapped[str | None] = mapped_column("class", String(50))
    level: Mapped[int | None] = mapped_column()
    max_hp: Mapped[int | None] = mapped_column()
    current_hp: Mapped[int | None] = mapped_column()
    sheet_data: Mapped[dict | None] = mapped_column(JSON)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)

class Tokens(Base):
    __tablename__ = "tokens"

    token_id: Mapped[int] = mapped_column(primary_key=True)
    session_id: Mapped[int] = mapped_column(ForeignKey("sessions.session_id"), nullable=False)
    character_id: Mapped[int | None] = mapped_column(ForeignKey("characters.character_id"))
    non_playable_character_id: Mapped[int | None] = mapped_column(ForeignKey("non_playable_characters.non_playable_character_id"))
    monster_id: Mapped[int | None] = mapped_column(ForeignKey("monsters.monster_id"))
    character_name: Mapped[str | None] = mapped_column()
    npc_name: Mapped[str | None] = mapped_column()
    monster_name: Mapped[str | None] = mapped_column()
    x: Mapped[float] = mapped_column(nullable=False, default=0)
    y: Mapped[float] = mapped_column(nullable=False, default=0)
    current_hp: Mapped[int | None] = mapped_column()
    max_hp: Mapped[int | None] = mapped_column()
    image_path: Mapped[str | None] = mapped_column(String(255))
    visible: Mapped[bool] = mapped_column(default=True, nullable=False)
    color: Mapped[str] = mapped_column(default='green')

    __table_args__ = (
        CheckConstraint(
            "num_nonnulls(character_id, non_playable_character_id, monster_id) = 1",
            name="token_owner_check",
        ),
    )

class Chats(Base):
    __tablename__ = "chat"

    chat_id: Mapped[int] = mapped_column(primary_key=True)
    session_id: Mapped[int] = mapped_column(ForeignKey("sessions.session_id"), nullable=False)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.user_id"), nullable=False)
    message: Mapped[str] = mapped_column(Text, nullable=False)
    sent_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)


class Monsters(Base):
    __tablename__ = "monsters"

    monster_id: Mapped[int] = mapped_column(primary_key=True)
    monster_name: Mapped[str] = mapped_column(String(50), nullable=False)
    challenge_rating: Mapped[str | None] = mapped_column(String(10), nullable=True)
    experience_points: Mapped[int] = mapped_column(nullable=False)
    max_hp: Mapped[int] = mapped_column(nullable=False)
    armor_class: Mapped[int] = mapped_column(nullable=False)
    monster_type: Mapped[str] = mapped_column(String(50), nullable=False)