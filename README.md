# SkillSwap

SkillSwap is a peer-to-peer skill exchange platform built for students. It allows students to discover other students based on the skills they can teach and the skills they want to learn, send skill-swap requests, manage sessions, complete sessions, submit ratings, and earn gamification points.

## Features

- Student authentication and login
- Student profiles with bio, college/department and avatar
- Add skills to teach and skills to learn
- Skill-based student matching
- View detailed student profiles
- Send and manage skill-swap requests
- Accept or reject swap requests
- Schedule and manage sessions
- Mark accepted sessions as completed
- Rate completed sessions with stars and comments
- Gamification points for completed activities
- Leaderboard with student rankings
- Achievement badges
- Responsive and student-friendly interface

## Tech Stack

### Frontend
- React
- Vite
- React Router
- Tailwind CSS
- Lucide React

### Backend
- Python
- FastAPI
- SQLite
- REST API
- JWT-based authentication

## Project Structure

```text
skillswap/
├── backend/
│   ├── app/
│   ├── tests/
│   ├── requirements.txt
│   └── seed.py
│
├── frontend/
│   ├── src/
│   ├── public/
│   ├── package.json
│   └── vite.config.js
│
├── .gitignore
└── README.md
