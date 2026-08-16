# SkillSwap Backend API

SkillSwap is a peer-to-peer student skill-swapping platform where students can exchange skills (e.g., teaching Python in exchange for learning Photoshop) using a rule-based reciprocal matching engine, session scheduling, peer reviews, and gamification badges.

---

## Tech Stack
- **Python 3.12+**
- **FastAPI** (Modern, high-performance web framework)
- **PostgreSQL & SQLAlchemy** (Declarative ORM with SQLite auto-fallback for local zero-config dev)
- **Pydantic v2** (Schema validation & serialization)
- **JWT (JSON Web Tokens)** with `bcrypt` password hashing
- **RESTful API Architecture**

---

## Project Structure

```
backend/
├── app/
│   ├── main.py                  # FastAPI app factory, CORS, global error handlers
│   ├── database.py              # SQLAlchemy engine & session management
│   │
│   ├── core/                    # Core configuration and security
│   │   ├── config.py            # Environment variables & settings
│   │   ├── security.py          # Password hashing (bcrypt) & JWT token create/decode
│   │   ├── dependencies.py      # HTTP Bearer auth dependencies (get_current_user)
│   │   └── exceptions.py        # Exception handlers ensuring {"error": "..."} format
│   │
│   ├── models/                  # SQLAlchemy ORM models
│   │   ├── user.py              # User credentials & authentication
│   │   ├── profile.py           # Student profile & stats
│   │   ├── skill.py             # Master skills, TeachingSkills, LearningSkills
│   │   ├── availability.py      # Availability schedule slots
│   │   ├── session.py           # Skill-swap sessions & status state machine
│   │   ├── rating.py            # Peer ratings & reviews
│   │   └── gamification.py      # Points ledger & Badges
│   │
│   ├── schemas/                 # Pydantic schemas (Data Contracts)
│   │   ├── auth.py              # Signup, Login, Token schemas
│   │   ├── profile.py           # Profile responses & update schemas
│   │   ├── student.py           # Public student details schema
│   │   ├── match.py             # Smart match breakdown & results
│   │   ├── session.py           # Session request, status update schemas
│   │   ├── rating.py            # Session rating schemas
│   │   ├── leaderboard.py       # Leaderboard entry & badge schemas
│   │   └── common.py            # AvailabilitySlot & ErrorResponse
│   │
│   ├── routers/                 # REST API endpoints
│   │   ├── auth.py              # POST /auth/signup, POST /auth/login
│   │   ├── profile.py           # GET /profile/me, PUT /profile/me
│   │   ├── students.py          # GET /students/{student_id}
│   │   ├── matches.py           # GET /matches
│   │   ├── sessions.py          # POST /sessions, GET /sessions, PATCH /sessions/{id}, PATCH /sessions/{id}/complete
│   │   ├── ratings.py           # POST /ratings
│   │   └── leaderboard.py       # GET /leaderboard
│   │
│   └── services/                # Business logic layer
│       ├── auth_service.py      # Registration & authentication
│       ├── profile_service.py   # Profile and skill updates
│       ├── match_service.py     # Deterministic reciprocal matching engine
│       ├── session_service.py   # Session lifecycle and point awarding
│       ├── rating_service.py    # Ratings and score recalculation
│       ├── gamification_service.py # Points & Badge triggers
│       └── leaderboard_service.py  # Leaderboard ranking query
│
├── tests/                       # Automated pytest test suite
│   └── test_api.py
├── seed.py                      # Database seeder with realistic test data
├── requirements.txt             # Project dependencies
├── .env.example                 # Environment variables template
└── README.md                    # Backend documentation
```

---

## Getting Started

### 1. Installation & Virtual Environment

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
.\venv\Scripts\activate
# Linux/macOS:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Environment Configuration

Copy `.env.example` to `.env`:
```bash
cp .env.example .env
```

Example `.env` settings:
```env
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/skillswap_db
SECRET_KEY=your-super-secret-jwt-key
ACCESS_TOKEN_EXPIRE_MINUTES=1440
CORS_ORIGINS=http://localhost:5173,http://127.0.0.1:5173
```
*(Note: If PostgreSQL is not active locally, the application automatically falls back to SQLite `skillswap.db` for instant development).*

### 3. Seed Sample Data

Run the database seeder to populate sample students (including reciprocal pairs like Python $\leftrightarrow$ Photoshop), skills, sessions, and badges:

```bash
python seed.py
```

### 4. Run the Backend Server

```bash
uvicorn app.main:app --reload --port 8000
```

- API Base URL: `http://localhost:8000`
- Interactive OpenAPI Docs (Swagger UI): `http://localhost:8000/docs`
- ReDoc Documentation: `http://localhost:8000/redoc`

---

## API Endpoints

All errors strictly return the standardized JSON contract:
```json
{
  "error": "human readable message"
}
```

### 1. Authentication
- `POST /auth/signup` - Register a new student. Returns JWT Bearer token.
- `POST /auth/login` - Authenticate with email & password. Returns JWT Bearer token.

### 2. Profile Management
- `GET /profile/me` - Fetch authenticated student profile, skills to teach, skills to learn, availability, and badges.
- `PUT /profile/me` - Update full name, bio, skills to teach/learn with proficiency levels, and availability slots.

### 3. Smart Matching
- `GET /matches` - Compute and return ranked peer matches using the rule-based reciprocal matching algorithm.

### 4. Student Details
- `GET /students/{student_id}` - View another student's public profile, skills, ratings, and availability.

### 5. Session Management
- `POST /sessions` - Send a skill-swap session request (`receiver_id`, `skill_name`, `day`, `start`, `end`, `message`).
- `GET /sessions?status={pending|accepted|rejected|completed}` - List all sessions involving the current student (filter by status).
- `PATCH /sessions/{session_id}` - Accept or Decline an incoming session request (`{"status": "accepted"}` or `{"status": "rejected"}`). *Only the receiver can perform this action.*
- `PATCH /sessions/{session_id}/complete` - Mark an accepted session as completed (triggers automatic point allocation and badge unlocking).

### 6. Ratings & Reviews
- `POST /ratings` - Submit a 1–5 star rating and feedback comment for a completed session. Automatically recalculates partner average rating and awards bonus points.

### 7. Leaderboard & Gamification
- `GET /leaderboard` - Get top students ranked by points, showcasing their completed sessions, average rating, and unlocked badges.

---

## Rule-Based Smart Matching Algorithm

The matching engine in `app/services/match_service.py` evaluates candidate peers against the authenticated student using 4 explainable, deterministic components:

$$\text{Total Match Score (0 - 100)} = \text{Skill Match (Max 45)} + \text{Proficiency (Max 15)} + \text{Availability (Max 20)} + \text{Teacher Rating (Max 20)}$$

1. **Reciprocal vs One-Way Skill Overlap (Max 45 pts)**:
   - **Reciprocal Match** ($A$ teaches what $B$ wants **AND** $B$ teaches what $A$ wants): **42 to 45 pts** + `is_reciprocal: true`.
   - **One-Way Match** ($B$ teaches what $A$ wants): **15 to 20 pts**.
2. **Proficiency Compatibility (Max 15 pts)**:
   - $B$'s teaching proficiency $\ge A$'s desired learning proficiency: **+15 pts**.
   - $B$'s teaching proficiency is 1 step lower: **+8 pts**.
3. **Availability Overlap (Max 20 pts)**:
   - Checks matching days where $\max(A_{\text{start}}, B_{\text{start}}) < \min(A_{\text{end}}, B_{\text{end}})$ with duration $\ge 30$ mins: **+10 pts per slot (capped at 20 pts)**.
4. **Teacher Rating (Max 20 pts)**:
   - Scaled proportional to $B$'s historical rating: $(\text{average\_rating} / 5.0) \times 20$ pts. (Default 14 pts for new peers).

---

## Running Tests

Run the comprehensive automated test suite with pytest:

```bash
python -m pytest
```
