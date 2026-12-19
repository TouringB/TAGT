-- -- I used chatgpt to help figure out the best schema through my own work and had it finalize it. The code is written by ChatGPT
-- ============================================
-- THE ADVENTURER'S GUILD TABLE
-- Database Schema
-- PostgreSQL
--
-- Schema based on the SQLAlchemy models.py file.
-- ============================================


-- ============================================
-- USERS
-- ============================================

CREATE TABLE users (
    user_id SERIAL PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL
);


-- ============================================
-- CAMPAIGNS
-- ============================================

CREATE TABLE campaigns (
    campaign_id SERIAL PRIMARY KEY,
    owner_id INT NOT NULL,
    title VARCHAR(63) NOT NULL,
    description VARCHAR(255),
    invite_code VARCHAR(20) UNIQUE NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL,

    CONSTRAINT fk_campaign_owner
        FOREIGN KEY (owner_id)
        REFERENCES users(user_id)
);


-- ============================================
-- CAMPAIGN MEMBERS
-- ============================================

CREATE TABLE campaign_members (
    campaign_member_id SERIAL PRIMARY KEY,
    campaign_id INT NOT NULL,
    user_id INT NOT NULL,
    role VARCHAR(20) NOT NULL DEFAULT 'PLAYER',
    joined_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL,

    CONSTRAINT fk_campaign_member_campaign
        FOREIGN KEY (campaign_id)
        REFERENCES campaigns(campaign_id)
        ON DELETE CASCADE,

    CONSTRAINT fk_campaign_member_user
        FOREIGN KEY (user_id)
        REFERENCES users(user_id),

    CONSTRAINT unique_campaign_member
        UNIQUE (campaign_id, user_id)
);


-- ============================================
-- CHARACTERS
-- ============================================

CREATE TABLE characters (
    character_id SERIAL PRIMARY KEY,
    user_id INT NOT NULL,
    name VARCHAR(100) NOT NULL,
    character_class VARCHAR(50),
    level INT NOT NULL DEFAULT 1,
    max_hp INT,
    current_hp INT,
    sheet_data JSON,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL,

    CONSTRAINT fk_character_user
        FOREIGN KEY (user_id)
        REFERENCES users(user_id)
);


-- ============================================
-- MAPS
-- ============================================

CREATE TABLE maps (
    map_id SERIAL PRIMARY KEY,
    campaign_id INT NOT NULL,
    name VARCHAR(100) NOT NULL,
    file_path VARCHAR(255) NOT NULL,
    width INT,
    height INT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL,
    z_index INT NOT NULL,
    fog_enabled BOOLEAN NOT NULL,
    x DOUBLE PRECISION NOT NULL,
    y DOUBLE PRECISION NOT NULL,
    scaling INT,

    CONSTRAINT fk_map_campaign
        FOREIGN KEY (campaign_id)
        REFERENCES campaigns(campaign_id)
        ON DELETE CASCADE
);


-- ============================================
-- SESSIONS
-- ============================================

CREATE TABLE sessions (
    session_id SERIAL PRIMARY KEY,
    campaign_id INT NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'PLANNED',
    session_number INT NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL,
    started_at TIMESTAMP WITH TIME ZONE,
    ended_at TIMESTAMP WITH TIME ZONE,

    CONSTRAINT fk_session_campaign
        FOREIGN KEY (campaign_id)
        REFERENCES campaigns(campaign_id)
        ON DELETE CASCADE
);


-- ============================================
-- NON-PLAYABLE CHARACTERS
-- ============================================

CREATE TABLE non_playable_characters (
    non_playable_character_id SERIAL PRIMARY KEY,
    user_id INT NOT NULL,
    campaign_id INT NOT NULL,
    name VARCHAR(100) NOT NULL,
    "class" VARCHAR(50),
    level INT,
    max_hp INT,
    current_hp INT,
    sheet_data JSON,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL,

    CONSTRAINT fk_npc_user
        FOREIGN KEY (user_id)
        REFERENCES users(user_id),

    CONSTRAINT fk_npc_campaign
        FOREIGN KEY (campaign_id)
        REFERENCES campaigns(campaign_id)
        ON DELETE CASCADE
);


-- ============================================
-- MONSTERS
-- ============================================

CREATE TABLE monsters (
    monster_id SERIAL PRIMARY KEY,
    monster_name VARCHAR(50) NOT NULL,
    challenge_rating VARCHAR(10),
    experience_points INT NOT NULL,
    max_hp INT NOT NULL,
    armor_class INT NOT NULL,
    monster_type VARCHAR(50) NOT NULL
);


-- ============================================
-- TOKENS
-- ============================================

CREATE TABLE tokens (
    token_id SERIAL PRIMARY KEY,
    session_id INT NOT NULL,
    character_id INT,
    non_playable_character_id INT,
    monster_id INT,
    character_name VARCHAR,
    npc_name VARCHAR,
    monster_name VARCHAR,
    x DOUBLE PRECISION NOT NULL DEFAULT 0,
    y DOUBLE PRECISION NOT NULL DEFAULT 0,
    current_hp INT,
    max_hp INT,
    image_path VARCHAR(255),
    visible BOOLEAN NOT NULL DEFAULT TRUE,
    color VARCHAR NOT NULL DEFAULT 'green',

    CONSTRAINT fk_token_session
        FOREIGN KEY (session_id)
        REFERENCES sessions(session_id),

    CONSTRAINT fk_token_character
        FOREIGN KEY (character_id)
        REFERENCES characters(character_id),

    CONSTRAINT fk_token_npc
        FOREIGN KEY (non_playable_character_id)
        REFERENCES non_playable_characters(non_playable_character_id),

    CONSTRAINT fk_token_monster
        FOREIGN KEY (monster_id)
        REFERENCES monsters(monster_id),

    CONSTRAINT token_owner_check
        CHECK (
            num_nonnulls(
                character_id,
                non_playable_character_id,
                monster_id
            ) = 1
        )
);


-- ============================================
-- CHAT
-- ============================================

CREATE TABLE chat (
    chat_id SERIAL PRIMARY KEY,
    session_id INT NOT NULL,
    user_id INT NOT NULL,
    message TEXT NOT NULL,
    sent_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL,

    CONSTRAINT fk_chat_session
        FOREIGN KEY (session_id)
        REFERENCES sessions(session_id),

    CONSTRAINT fk_chat_user
        FOREIGN KEY (user_id)
        REFERENCES users(user_id)
);