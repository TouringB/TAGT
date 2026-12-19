# Advised to use ChatGPT to write test cases by Josh Weese. I will update my AI use to reflect this decision
# All Code in this file was written by ChatGPT based off of my main.py file to test my fastapi endpoints

from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from fastapi.testclient import TestClient

import main

@pytest.fixture
def client():
    main.app.dependency_overrides[main.auth.get_current_user] = lambda: "testuser"
    main.app.dependency_overrides[main.get_db] = lambda: None

    yield TestClient(main.app)

    main.app.dependency_overrides.clear()


def test_root(client):
    """Test root returns valid string"""
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == "Welcome to The Adventurer's Guild Table"


def test_register_success(client, monkeypatch):
    """ Checks for a successful registration """
    monkeypatch.setattr(main.crud, "get_user", Mock(return_value=None))
    monkeypatch.setattr(main.auth, "hash_password", Mock(return_value="hashed-password"))
    created_user = {"username": "newuser"}
    create_user = Mock(return_value=created_user)
    monkeypatch.setattr(main.crud, "create_user", create_user)

    response = client.post("/register/", json={"username": "newuser", "password": "password123"})

    assert response.status_code == 200
    assert response.json() == created_user
    create_user.assert_called_once()
    assert create_user.call_args.args[1].password == "hashed-password"


def test_register_duplicate_username(client, monkeypatch):
    """ Checks duplicate usernames because they are supposed to be unique """
    monkeypatch.setattr(main.crud, "get_user", Mock(return_value=SimpleNamespace(username="existinguser")))
    create_user = Mock()
    monkeypatch.setattr(main.crud, "create_user", create_user)

    response = client.post("/register/", json={"username": "existinguser", "password": "password123"})

    assert response.status_code == 409
    assert response.json() == {"detail": "Username already exists"}
    create_user.assert_not_called()


def test_login_success(client, monkeypatch):
    """ Checks login success """
    user = SimpleNamespace(username="testuser", password_hash="hashed-password")
    monkeypatch.setattr(main.crud, "get_user", Mock(return_value=user))
    monkeypatch.setattr(main.auth, "verify_password", Mock(return_value=True))
    monkeypatch.setattr(main.auth, "create_access_token", Mock(return_value="test-jwt"))

    response = client.post("/login/", json={"username": "testuser", "password": "password123"})

    assert response.status_code == 200
    assert response.json() == {
        "message": "Login successful",
        "token": "test-jwt",
        "username": "testuser",
        "redirectUrl": "/campaign-dashboard",
    }


@pytest.mark.parametrize("user_exists,password_valid", [(False, False), (True, False)])
def test_login_invalid_credentials(client, monkeypatch, user_exists, password_valid):
    """ Checks invalid login attempt """
    user = SimpleNamespace(username="testuser", password_hash="hashed-password") if user_exists else None
    monkeypatch.setattr(main.crud, "get_user", Mock(return_value=user))
    verify_password = Mock(return_value=password_valid)
    monkeypatch.setattr(main.auth, "verify_password", verify_password)

    response = client.post("/login/", json={"username": "testuser", "password": "wrong-password"})

    assert response.status_code == 401
    assert response.json() == {"detail": "Invalid username or password"}
    if not user_exists:
        verify_password.assert_not_called()


def test_create_campaign_success(client, monkeypatch):
    """ Checks user creating a campaign """
    user = SimpleNamespace(user_id=7, username="testuser")
    campaign = {"campaign_id": 12, "title": "Test Campaign", "description": "A test"}
    monkeypatch.setattr(main.crud, "get_user", Mock(return_value=user))
    monkeypatch.setattr(main.crud, "get_campaign", Mock(return_value=None))
    monkeypatch.setattr(main.crud, "create_campaign", Mock(return_value=campaign))

    response = client.post("/create-campaign/", json={"title": "Test Campaign", "description": "A test"})

    assert response.status_code == 200
    assert response.json() == campaign


def test_create_campaign_duplicate_title(client, monkeypatch):
    """ Title should be unique per user """
    user = SimpleNamespace(user_id=7, username="testuser")
    monkeypatch.setattr(main.crud, "get_user", Mock(return_value=user))
    monkeypatch.setattr(main.crud, "get_campaign", Mock(return_value=SimpleNamespace(title="Existing Campaign")))
    create_campaign = Mock()
    monkeypatch.setattr(main.crud, "create_campaign", create_campaign)

    response = client.post("/create-campaign/", json={"title": "Existing Campaign", "description": "A test"})

    assert response.status_code == 200
    assert response.json() == {"error": "Title already exists"}
    create_campaign.assert_not_called()

# def test_create_campaign_duplicate_different_user(client, monkeypatch):


def test_campaign_dashboard(client, monkeypatch):
    """Checks that campaign dashboard returns owned and joined campaigns"""
    user = SimpleNamespace(user_id=7, username="testuser")

    owned_campaign = SimpleNamespace(
        campaign_id=12,
        title="Test Campaign",
        description="A test",
        created_at=None,
        updated_at=None,
        invite_code="ABC123"
    )

    joined_campaign = SimpleNamespace(
        campaign_id=13,
        title="Joined Campaign",
        description="Another test",
        created_at=None,
        updated_at=None,
        invite_code="XYZ789"
    )

    campaigns = (
        [(owned_campaign, 10)],
        [(joined_campaign, 11)]
    )

    monkeypatch.setattr(main.crud, "get_user", Mock(return_value=user))
    monkeypatch.setattr(main.crud, "get_campaigns", Mock(return_value=campaigns))

    response = client.get("/campaign-dashboard/")

    assert response.status_code == 200
    assert len(response.json()["owned_campaigns"]) == 1
    assert len(response.json()["joined_campaigns"]) == 1
    assert response.json()["owned_campaigns"][0]["session_id"] == 10
    assert response.json()["joined_campaigns"][0]["session_id"] == 11


def test_get_campaign_success(client, monkeypatch):
    """ Checks to see if campaigns are returned on login """
    user = SimpleNamespace(user_id=7, username="testuser")
    campaign = {"campaign_id": 12, "title": "Test Campaign"}
    monkeypatch.setattr(main.crud, "get_user", Mock(return_value=user))
    monkeypatch.setattr(main.crud, "get_campaign_by_id", Mock(return_value=campaign))

    response = client.get("/campaign/12/")

    assert response.status_code == 200
    assert response.json() == campaign


def test_get_campaign_not_found(client, monkeypatch):
    """ Checks if there is a non-existant campaign """
    user = SimpleNamespace(user_id=7, username="testuser")
    monkeypatch.setattr(main.crud, "get_user", Mock(return_value=user))
    monkeypatch.setattr(main.crud, "get_campaign_by_id", Mock(return_value=None))

    response = client.get("/campaign/999/")

    assert response.status_code == 200
    assert response.json() == {"error": "Campaign not found"}


def test_join_campaign_success(client, monkeypatch):
    user = SimpleNamespace(user_id=7, username="testuser")
    player = SimpleNamespace(campaign_id=12)
    monkeypatch.setattr(main.crud, "get_user", Mock(return_value=user))
    monkeypatch.setattr(main.crud, "add_player", Mock(return_value=player))

    response = client.post("/campaign/join-campaign/", json={"invite_code": "ABC123"})

    assert response.status_code == 200
    assert response.json() == {"redirectUrl": "/campaign/12"}


def test_join_campaign_invalid_invite_code(client, monkeypatch):
    user = SimpleNamespace(user_id=7, username="testuser")
    monkeypatch.setattr(main.crud, "get_user", Mock(return_value=user))
    monkeypatch.setattr(main.crud, "add_player", Mock(return_value=None))

    response = client.post("/campaign/join-campaign/", json={"invite_code": "INVALID"})

    assert response.status_code == 200
    assert response.json() == {"error": "Invalid invite code"}


def test_generate_encounter_success(client, monkeypatch):
    user = SimpleNamespace(user_id=7, username="testuser")
    monsters = [{"monster_name": "Goblin", "experience_points": 50}]
    encounter = {"monsters": monsters, "cost": 50}
    monkeypatch.setattr(main.crud, "get_user", Mock(return_value=user))
    monkeypatch.setattr(main.crud, "get_monsters", Mock(return_value=monsters))
    generate = Mock(return_value=encounter)
    monkeypatch.setattr(main.random_encounter_generator, "simulated_annealing", generate)

    response = client.get("/campaign/12/generate-encounter/")

    assert response.status_code == 200
    assert response.json() == encounter
    generate.assert_called_once_with(monsters, 1.5, 0.85)


def test_generate_encounter_no_monsters(client, monkeypatch):
    """Checks encounter generation when no monsters are available"""
    user = SimpleNamespace(user_id=7, username="testuser")

    monkeypatch.setattr(main.crud, "get_user", Mock(return_value=user))
    monkeypatch.setattr(main.crud, "get_monsters", Mock(return_value=None))

    generate = Mock()
    monkeypatch.setattr(
        main.random_encounter_generator,
        "simulated_annealing",
        generate
    )

    response = client.post(
        "/campaign/12/generate-encounter/",
        json={
            "num_players": 4,
            "monster_type": ["Humanoid"],
            "num_enemies": 2,
            "difficulty": "easy",
            "strict": False
        }
    )

    assert response.status_code == 200
    assert response.json() == {"detail": "Encounter failed"}
    generate.assert_not_called()

def test_upload_map_success(client, monkeypatch):
    """Checks successful map upload"""
    user = SimpleNamespace(user_id=7, username="testuser")
    uploaded_map = {"map_id": 1, "name": "test-map.png"}

    monkeypatch.setattr(main.crud, "get_user", Mock(return_value=user))
    upload_map = Mock(return_value=uploaded_map)
    monkeypatch.setattr(main.crud, "upload_map", upload_map)

    response = client.post(
        "/12/upload-map/",
        files={"map_file": ("test-map.png", b"fake image data", "image/png")},
        data={
            "width": 1000,
            "height": 800,
            "z_index": 1,
            "fog_enabled": "false"
        }
    )

    assert response.status_code == 200
    assert response.json() == uploaded_map
    upload_map.assert_called_once()


def test_upload_map_user_not_found(client, monkeypatch):
    """Checks map upload when user does not exist"""
    monkeypatch.setattr(main.crud, "get_user", Mock(return_value=None))
    upload_map = Mock()
    monkeypatch.setattr(main.crud, "upload_map", upload_map)

    response = client.post(
        "/12/upload-map/",
        files={"map_file": ("test-map.png", b"fake image data", "image/png")},
        data={
            "width": 1000,
            "height": 800,
            "z_index": 1,
            "fog_enabled": "false"
        }
    )

    assert response.status_code == 200
    assert response.json() == {
        "error": "User not found",
        "redirectUrl": "/login"
    }
    upload_map.assert_not_called()


def test_create_session_success(client, monkeypatch):
    """Checks successful session creation"""
    session = {"session_id": 10, "campaign_id": 12}

    create_session = Mock(return_value=session)
    monkeypatch.setattr(main.crud, "create_session", create_session)

    response = client.post("/campaign/12/create-session")

    assert response.status_code == 200
    assert response.json() == session
    create_session.assert_called_once_with(None, 12)


def test_get_session_success(client, monkeypatch):
    """Checks retrieving a campaign session"""
    session = {"session_id": 10, "campaign_id": 12}

    monkeypatch.setattr(main.crud, "get_session", Mock(return_value=session))

    response = client.get("/campaign/12/get-session")

    assert response.status_code == 200
    assert response.json() == session


def test_get_maps_success(client, monkeypatch):
    """Checks retrieving campaign maps"""
    user = SimpleNamespace(user_id=7, username="testuser")
    maps = [{"map_id": 1, "name": "test-map.png"}]

    monkeypatch.setattr(main.crud, "get_user", Mock(return_value=user))
    monkeypatch.setattr(main.crud, "get_maps", Mock(return_value=maps))

    response = client.get("/12/get-maps")

    assert response.status_code == 200
    assert response.json() == maps


def test_get_maps_user_not_found(client, monkeypatch):
    """Checks map retrieval when user does not exist"""
    monkeypatch.setattr(main.crud, "get_user", Mock(return_value=None))
    get_maps = Mock()
    monkeypatch.setattr(main.crud, "get_maps", get_maps)

    response = client.get("/12/get-maps")

    assert response.status_code == 200
    assert response.json() == {
        "error": "User not found",
        "redirectUrl": "/login"
    }
    get_maps.assert_not_called()


def test_get_characters_success(client, monkeypatch):
    """Checks retrieving a user's characters"""
    user = SimpleNamespace(user_id=7, username="testuser")
    characters = [{"character_id": 1, "name": "Test Character"}]

    monkeypatch.setattr(main.crud, "get_user", Mock(return_value=user))
    monkeypatch.setattr(main.crud, "get_characters", Mock(return_value=characters))

    response = client.get("/characters")

    assert response.status_code == 200
    assert response.json() == characters


def test_get_characters_user_not_found(client, monkeypatch):
    """Checks character retrieval when user does not exist"""
    monkeypatch.setattr(main.crud, "get_user", Mock(return_value=None))
    get_characters = Mock()
    monkeypatch.setattr(main.crud, "get_characters", get_characters)

    response = client.get("/characters")

    assert response.status_code == 200
    assert response.json() == {
        "error": "User not found",
        "redirectUrl": "/login"
    }
    get_characters.assert_not_called()


def test_get_characters_empty(client, monkeypatch):
    """Checks retrieving characters when the user has none"""
    user = SimpleNamespace(user_id=7, username="testuser")

    monkeypatch.setattr(main.crud, "get_user", Mock(return_value=user))
    monkeypatch.setattr(main.crud, "get_characters", Mock(return_value=None))

    response = client.get("/characters")

    assert response.status_code == 200
    assert response.json() == ["No characters"]


def test_get_npcs_success(client, monkeypatch):
    """Checks retrieving a user's NPCs"""
    user = SimpleNamespace(user_id=7, username="testuser")
    npcs = [{"npc_id": 1, "name": "Test NPC"}]

    monkeypatch.setattr(main.crud, "get_user", Mock(return_value=user))
    monkeypatch.setattr(main.crud, "get_npcs", Mock(return_value=npcs))

    response = client.get("/npcs")

    assert response.status_code == 200
    assert response.json() == npcs


def test_get_npcs_empty(client, monkeypatch):
    """Checks retrieving NPCs when the user has none"""
    user = SimpleNamespace(user_id=7, username="testuser")

    monkeypatch.setattr(main.crud, "get_user", Mock(return_value=user))
    monkeypatch.setattr(main.crud, "get_npcs", Mock(return_value=None))

    response = client.get("/npcs")

    assert response.status_code == 200
    assert response.json() == []


def test_get_npcs_user_not_found(client, monkeypatch):
    """Checks NPC retrieval when user does not exist"""
    monkeypatch.setattr(main.crud, "get_user", Mock(return_value=None))

    response = client.get("/npcs")

    assert response.status_code == 401
    assert response.json() == {"detail": "User not found"}


def test_get_tokens_success(client, monkeypatch):
    """Checks retrieving tokens for a campaign session"""
    tokens = [{"token_id": 1, "name": "Goblin"}]
    get_tokens = Mock(return_value=tokens)
    monkeypatch.setattr(main.crud, "get_tokens", get_tokens)

    response = client.post(
        "/12/get-tokens",
        json={"session_id": 10}
    )

    assert response.status_code == 200
    assert response.json() == tokens
    get_tokens.assert_called_once()


def test_generate_encounter_success(client, monkeypatch):
    """Checks successful encounter generation using the current POST endpoint"""
    user = SimpleNamespace(user_id=7, username="testuser")
    monsters = [{"monster_name": "Goblin", "experience_points": 50}]
    encounter = {"monsters": monsters, "cost": 50}

    monkeypatch.setattr(main.crud, "get_user", Mock(return_value=user))
    monkeypatch.setattr(main.crud, "get_monsters", Mock(return_value=monsters))

    generate = Mock(return_value=encounter)
    monkeypatch.setattr(
        main.random_encounter_generator,
        "simulated_annealing",
        generate
    )

    response = client.post(
        "/campaign/12/generate-encounter/",
        json={
            "num_players": 4,
            "monster_type": ["Humanoid"],
            "num_enemies": 2,
            "difficulty": "easy",
            "strict": False
        }
    )

    assert response.status_code == 200
    assert response.json() == encounter
    generate.assert_called_once_with(
        monsters,
        main.schemas.UserGenerateEncounter(
            num_players=4,
            monster_type=["Humanoid"],
            num_enemies=2,
            difficulty="easy",
            strict=False
        ),
        avg_level=3,
        temp=20.0,
        cooling_rate=0.92,
        temp_min=0.001
    )

def test_create_character_success(client, monkeypatch):
    """Checks successful character creation"""
    user = SimpleNamespace(user_id=7, username="testuser")
    character = {
        "character_id": 1,
        "user_id": 7,
        "name": "Aragorn",
        "character_class": "Ranger",
        "level": 5,
        "max_hp": 40,
        "current_hp": 40,
        "sheet_data": {},
        "created_at": "2026-01-01T00:00:00",
        "updated_at": "2026-01-01T00:00:00"
    }

    monkeypatch.setattr(main.crud, "get_user", Mock(return_value=user))
    monkeypatch.setattr(main.crud, "create_character", Mock(return_value=character))

    response = client.post("/create-character", json={
        "name": "Aragorn",
        "character_class": "Ranger",
        "level": 5,
        "max_hp": 40,
        "current_hp": 40,
        "sheet_data": {}
    })

    assert response.status_code == 200
    assert response.json() == character


def test_create_character_user_not_found(client, monkeypatch):
    """Checks character creation when user does not exist"""
    monkeypatch.setattr(main.crud, "get_user", Mock(return_value=None))

    create_character = Mock()
    monkeypatch.setattr(main.crud, "create_character", create_character)

    response = client.post("/create-character", json={
        "name": "Aragorn",
        "character_class": "Ranger",
        "level": 5,
        "sheet_data": {}
    })

    assert response.status_code == 404
    assert response.json() == {"detail": "User not found"}
    create_character.assert_not_called()


def test_create_character_failure(client, monkeypatch):
    """Checks when character creation fails"""
    user = SimpleNamespace(user_id=7, username="testuser")

    monkeypatch.setattr(main.crud, "get_user", Mock(return_value=user))
    monkeypatch.setattr(main.crud, "create_character", Mock(return_value=None))

    response = client.post("/create-character", json={
        "name": "Aragorn",
        "character_class": "Ranger",
        "level": 5,
        "sheet_data": {}
    })

    assert response.status_code == 400
    assert response.json() == {"detail": "Character not created"}


def test_update_character_success(client, monkeypatch):
    """Checks successful character update"""
    user = SimpleNamespace(user_id=7, username="testuser")
    character = {
        "character_id": 1,
        "user_id": 7,
        "name": "Aragorn Updated",
        "character_class": "Ranger",
        "level": 6,
        "max_hp": 50,
        "current_hp": 50,
        "sheet_data": {},
        "created_at": "2026-01-01T00:00:00",
        "updated_at": "2026-01-02T00:00:00"
    }

    update_character = Mock(return_value=character)
    monkeypatch.setattr(main.crud, "get_user", Mock(return_value=user))
    monkeypatch.setattr(main.crud, "update_character", update_character)

    response = client.post("/update-character/1", json={
        "name": "Aragorn Updated",
        "character_class": "Ranger",
        "level": 6,
        "max_hp": 50,
        "current_hp": 50,
        "sheet_data": {}
    })

    assert response.status_code == 200
    assert response.json() == character
    update_character.assert_called_once()


def test_update_character_not_found(client, monkeypatch):
    """Checks update when character does not exist"""
    user = SimpleNamespace(user_id=7, username="testuser")

    monkeypatch.setattr(main.crud, "get_user", Mock(return_value=user))
    monkeypatch.setattr(main.crud, "update_character", Mock(return_value=None))

    response = client.post("/update-character/999", json={
        "name": "Missing Character",
        "level": 1,
        "sheet_data": {}
    })

    assert response.status_code == 404
    assert response.json() == {"detail": "Character not found"}

def test_create_npc_success(client, monkeypatch):
    """Checks successful NPC creation"""
    user = SimpleNamespace(user_id=7, username="testuser")
    npc = {
        "non_playable_character_id": 1,
        "campaign_id": 12,
        "user_id": 7,
        "name": "Gandalf",
        "character_class": "Wizard",
        "level": 10,
        "max_hp": 80,
        "current_hp": 80,
        "sheet_data": {},
        "created_at": "2026-01-01T00:00:00",
        "updated_at": "2026-01-01T00:00:00"
    }

    monkeypatch.setattr(main.crud, "get_user", Mock(return_value=user))
    monkeypatch.setattr(main.crud, "create_npc", Mock(return_value=npc))

    response = client.post("/create-npc", json={
        "campaign_id": 12,
        "name": "Gandalf",
        "character_class": "Wizard",
        "level": 10,
        "max_hp": 80,
        "current_hp": 80,
        "sheet_data": {}
    })

    assert response.status_code == 200
    assert response.json() == npc


def test_create_npc_user_not_found(client, monkeypatch):
    """Checks NPC creation when user does not exist"""
    monkeypatch.setattr(main.crud, "get_user", Mock(return_value=None))

    create_npc = Mock()
    monkeypatch.setattr(main.crud, "create_npc", create_npc)

    response = client.post("/create-npc", json={
        "campaign_id": 12,
        "name": "Gandalf",
        "level": 10
    })

    assert response.status_code == 404
    assert response.json() == {"detail": "User not found"}
    create_npc.assert_not_called()


def test_create_npc_failure(client, monkeypatch):
    """Checks when NPC creation fails"""
    user = SimpleNamespace(user_id=7, username="testuser")

    monkeypatch.setattr(main.crud, "get_user", Mock(return_value=user))
    monkeypatch.setattr(main.crud, "create_npc", Mock(return_value=None))

    response = client.post("/create-npc", json={
        "campaign_id": 12,
        "name": "Gandalf",
        "level": 10
    })

    assert response.status_code == 400
    assert response.json() == {"detail": "NPC not created"}

def test_create_token_success(client, monkeypatch):
    """Checks successful token creation"""
    user = SimpleNamespace(user_id=7, username="testuser")
    token = {"token_id": 1, "session_id": 10}

    monkeypatch.setattr(main.crud, "get_user", Mock(return_value=user))
    add_token = Mock(return_value=token)
    monkeypatch.setattr(main.crud, "add_character_token", add_token)

    response = client.post("/create-token", json={
        "session_id": 10,
        "token_id": 1,
        "character_id": 5,
        "x": 100,
        "y": 200,
        "visible": True
    })

    assert response.status_code == 200
    assert response.json() == token
    add_token.assert_called_once()


def test_create_token_user_not_found(client, monkeypatch):
    """Checks token creation when user does not exist"""
    monkeypatch.setattr(main.crud, "get_user", Mock(return_value=None))
    add_token = Mock()
    monkeypatch.setattr(main.crud, "add_character_token", add_token)

    response = client.post("/create-token", json={
        "session_id": 10,
        "x": 100,
        "y": 200,
        "visible": True
    })

    assert response.status_code == 200
    assert response.json()["error"] == "User not found"
    add_token.assert_not_called()


def test_create_tokens_success(client, monkeypatch):
    """Checks successful creation of multiple tokens"""
    user = SimpleNamespace(user_id=7, username="testuser")
    tokens = [{"token_id": 1}, {"token_id": 2}]

    monkeypatch.setattr(main.crud, "get_user", Mock(return_value=user))
    add_tokens = Mock(return_value=tokens)
    monkeypatch.setattr(main.crud, "add_enemy_tokens", add_tokens)

    response = client.post("/create-tokens", json=[
        {
            "session_id": 10,
            "x": 100,
            "y": 200,
            "visible": True,
            "monster_id": 1
        },
        {
            "session_id": 10,
            "x": 200,
            "y": 300,
            "visible": True,
            "monster_id": 2
        }
    ])

    assert response.status_code == 200
    assert response.json() == tokens
    add_tokens.assert_called_once()


def test_create_tokens_user_not_found(client, monkeypatch):
    """Checks multiple token creation when user does not exist"""
    monkeypatch.setattr(main.crud, "get_user", Mock(return_value=None))
    add_tokens = Mock()
    monkeypatch.setattr(main.crud, "add_enemy_tokens", add_tokens)

    response = client.post("/create-tokens", json=[
        {
            "session_id": 10,
            "x": 100,
            "y": 200,
            "visible": True
        }
    ])

    assert response.status_code == 200
    assert response.json()["error"] == "User not found"
    add_tokens.assert_not_called()


def test_delete_token_success(client, monkeypatch):
    """Checks successful token deletion"""
    user = SimpleNamespace(user_id=7, username="testuser")
    delete_token = Mock()

    monkeypatch.setattr(main.crud, "get_user", Mock(return_value=user))
    monkeypatch.setattr(main.crud, "delete_token", delete_token)

    response = client.post(
        "/campaign/12/delete-token",
        json={"session_id": 10, "token_id": 1}
    )

    assert response.status_code == 200
    delete_token.assert_called_once()


def test_delete_token_user_not_found(client, monkeypatch):
    """Checks token deletion when user does not exist"""
    monkeypatch.setattr(main.crud, "get_user", Mock(return_value=None))
    delete_token = Mock()
    monkeypatch.setattr(main.crud, "delete_token", delete_token)

    response = client.post(
        "/campaign/12/delete-token",
        json={"session_id": 10, "token_id": 1}
    )

    assert response.status_code == 200
    assert response.json()["error"] == "User not found"
    delete_token.assert_not_called()

def test_delete_campaign_success(client, monkeypatch):
    """Checks successful campaign deletion"""
    user = SimpleNamespace(user_id=7, username="testuser")
    delete_campaign = Mock()

    monkeypatch.setattr(main.crud, "get_user", Mock(return_value=user))
    monkeypatch.setattr(main.crud, "delete_campaign", delete_campaign)

    response = client.post(
        "/delete-campaign/12",
        json={"title": "Test Campaign"}
    )

    assert response.status_code == 200
    delete_campaign.assert_called_once_with(None, 12, "Test Campaign")


def test_delete_joined_campaign_success(client, monkeypatch):
    """Checks successful removal from a joined campaign"""
    user = SimpleNamespace(user_id=7, username="testuser")
    remove_campaign = Mock()

    monkeypatch.setattr(main.crud, "get_user", Mock(return_value=user))
    monkeypatch.setattr(main.crud, "remove_campaign", remove_campaign)

    response = client.post(
        "/remove-campaign/12",
        json={"title": "Test Campaign"}
    )

    assert response.status_code == 200
    remove_campaign.assert_called_once()


def test_delete_character_success(client, monkeypatch):
    """Checks successful character deletion"""
    user = SimpleNamespace(user_id=7, username="testuser")
    delete_character = Mock()

    monkeypatch.setattr(main.crud, "get_user", Mock(return_value=user))
    monkeypatch.setattr(main.crud, "delete_character", delete_character)

    response = client.post(
        "/delete-character",
        json={"character_id": 1}
    )

    assert response.status_code == 200
    delete_character.assert_called_once_with(None, 1)


def test_delete_map_success(client, monkeypatch):
    """Checks successful map deletion"""
    user = SimpleNamespace(user_id=7, username="testuser")
    delete_map = Mock()

    monkeypatch.setattr(main.crud, "get_user", Mock(return_value=user))
    monkeypatch.setattr(main.crud, "delete_map", delete_map)

    response = client.post(
        "/campaign/12/delete-map",
        json={"map_id": 1, "session_id": 10}
    )

    assert response.status_code == 200
    delete_map.assert_called_once()

def test_update_session_success(client, monkeypatch):
    """Checks successful session update"""
    updated_session = {"session_id": 10, "is_active": True}
    update_session = Mock(return_value=updated_session)
    monkeypatch.setattr(main.crud, "update_session", update_session)

    response = client.post(
        "/campaign/12/start-session",
        json={"is_active": True}
    )

    assert response.status_code == 200
    assert response.json() == updated_session
    update_session.assert_called_once()