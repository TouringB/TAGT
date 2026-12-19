# The Adventurer's Guild Table (TAGT)

**CIS 598 Capstone Project — Fall 2026**  
**Student:** mwbradley

## Overview

The Adventurer's Guild Table (TAGT) is a web-based Virtual Tabletop (VTT) inspired by applications such as Roll20. It is designed to provide Dungeon Masters (DMs) and players with tools to manage and participate in Dungeons & Dragons campaigns remotely.

The primary goal of this project is to provide the core functionality of a virtual tabletop while introducing a customizable **Random Encounter Generator (REG)**. This feature uses simulated annealing to generate encounters based on user-defined parameters, helping Dungeon Masters create encounters without having to manually select every monster.

## Features

### Authentication and Campaign Management
- User registration and login.
- Create and manage campaigns.
- Join existing campaigns using invitation codes.
- Support for Dungeon Master and Player roles.
- Campaign session management.

### Virtual Tabletop
- Upload and display campaign maps.
- Add, move, and manage tokens on maps.
- Control token visibility.
- Real-time map and token updates.
- Separate Dungeon Master and Player visibility permissions.

### Character and NPC Management
- Create and edit character sheets.
- Manage character statistics and information.
- Create and manage non-player characters (NPCs).
- Associate characters and NPCs with campaign tokens.

### Communication and Dice Rolling
- Real-time campaign chat.
- WebSocket communication for live updates.
- Dice rolling with configurable dice notation.

### Random Encounter Generator
- Generate encounters using a simulated annealing algorithm.
- Select monster types and encounter difficulty.
- Configure the number of players and enemies.
- Evaluate potential encounters using a cost function.
- Retrieve monster information from the project's monster database.

## Technology Stack

| Component | Technology |
|---|---|
| Frontend | Vue 3 |
| Canvas / Map Rendering | Konva |
| Backend | Python |
| Backend Framework | FastAPI |
| Database | PostgreSQL |
| ORM | SQLAlchemy |
| Real-Time Communication | WebSockets |
| HTTP Requests | Axios |
| Algorithm | Simulated Annealing |
| Testing | Pytest, Playwright |

## Project Architecture

TAGT uses a client-server architecture.

### Frontend
The Vue 3 frontend is organized into reusable views and components. It handles user interaction, campaign navigation, character management, map rendering, and real-time interface updates.

### Backend
The FastAPI backend handles HTTP requests, authentication, application logic, database operations, and WebSocket connections.

### Database
PostgreSQL stores application data, including:
- Users
- Campaigns
- Campaign Members
- Sessions
- Characters
- Non-Player Characters
- Maps
- Tokens
- Monsters

SQLAlchemy is used as the Object-Relational Mapper (ORM) for database interactions.

### Real-Time Communication
WebSockets provide persistent connections between users in a campaign. They are used to synchronize chat messages, token movement, map movement, visibility changes, and other session updates.

## Getting Started

### Prerequisites

The following software is required to run the project:

- Python
- Node.js and npm
- Vue 3
- PostgreSQL
- Git

### 1. Clone the Repository

```bash
git clone <repository-url>
cd f26-capstone-mwbradley
```

### 2. Backend Setup

Navigate to the backend directory:

```bash
cd backend
```

Create and activate a Python virtual environment:

```bash
python -m venv venv
```

Windows:

```bash
venv\Scripts\activate
```

Install the backend dependencies:

```bash
pip install -r requirements.txt
```

Configure the PostgreSQL database connection using the backend's database configuration.

Start the FastAPI development server:

```bash
python -m uvicorn main:app --reload
```

The backend should now be available at:

`http://127.0.0.1:8000`

FastAPI's interactive API documentation is available at:

`http://127.0.0.1:8000/docs`

### 3. Frontend Setup

Open another terminal and navigate to the frontend directory:

```bash
cd frontend
```

Install the frontend dependencies:

```bash
npm install
```

Start the Vue development server:

```bash
npm run dev
```

Open the local development URL displayed in the terminal.

### 4. Database Configuration

Ensure PostgreSQL is running and that the database connection settings match your local environment.

The backend must be able to connect to the configured PostgreSQL database before the application can operate correctly.

There is a tables.sql file that you run once you connect it to PostgreSQL. Otherwise most things will not work if you do not have a working database.

## Project Structure

The repository is organized into frontend and backend directories.

```text
f26-capstone-mwbradley/
│
├── backend/
│   ├── data/
│   │   └── monsters.json
│   ├── uploads/
│   │   └── maps/
│   ├── main.py
│   ├── models.py
│   ├── schemas.py
│   ├── crud.py
│   ├── database.py
│   ├── auth.py
│   └── test_main.py
│
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── views/
│   │   └── services/
│   └── package.json
│
└── licenses/
    └── OGL-1.0a.txt
```

*Additional files and directories may exist beyond those shown above.*

## Testing

Backend testing is performed using Pytest and FastAPI's TestClient.

The backend tests cover API functionality, including CRUD operations for accounts, campaigns, and characters.

Playwright was also considered for automated frontend and browser-based testing.

Run the backend tests from the backend directory:

```bash
pytest
```

## Future Development

Potential future improvements include:

- Fog of War with Dungeon Master-controlled visibility.
- Physics-based 3D dice rolling.
- Distance calculator based on character movement speed.
- Campaign notes for players and Dungeon Masters.
- Soundscapes and playlist integration.
- Additional interface polish and performance improvements.

## Licensing

Monster data in this project is derived from the D&D 5e System Reference Document (SRD) and is used under the Open Game License Version 1.0a.

The applicable Open Game Content is located in:
- `backend/data/monsters.json`

See `licenses/OGL-1.0a.txt` for the license terms and copyright notices.

## Third-Party Data

Monster data is sourced from:

https://github.com/BTMorton/dnd-5e-srd

The data is subject to the licensing terms provided by its original source. See `licenses/OGL-1.0a.txt` for details.