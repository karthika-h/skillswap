import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.main import app
from app.database import Base, get_db
from app.services.gamification_service import ensure_initial_badges

SQLALCHEMY_TEST_DATABASE_URL = "sqlite:///./test_skillswap.db"
test_engine = create_engine(
    SQLALCHEMY_TEST_DATABASE_URL,
    connect_args={"check_same_thread": False}
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db


@pytest.fixture(autouse=True, scope="module")
def setup_test_db():
    Base.metadata.drop_all(bind=test_engine)
    Base.metadata.create_all(bind=test_engine)
    db = TestingSessionLocal()
    ensure_initial_badges(db)
    db.close()
    yield
    Base.metadata.drop_all(bind=test_engine)


client = TestClient(app)


def test_cors_headers():
    response = client.options(
        "/auth/login",
        headers={
            "Origin": "http://localhost:5173",
            "Access-Control-Request-Method": "POST",
        }
    )
    assert response.status_code == 200
    assert response.headers.get("access-control-allow-origin") == "http://localhost:5173"


def test_uniform_error_format_on_404_and_422():
    # 404 error check
    res_404 = client.get("/non-existent-endpoint")
    assert res_404.status_code == 404
    data_404 = res_404.json()
    assert "error" in data_404
    assert isinstance(data_404["error"], str)

    # 422 error check
    res_422 = client.post("/auth/signup", json={"email": "invalid-email"})
    assert res_422.status_code == 422
    data_422 = res_422.json()
    assert "error" in data_422
    assert isinstance(data_422["error"], str)


def test_auth_and_profile_flow():
    # 1. Register Student A (Alex)
    res_alex = client.post(
        "/auth/signup",
        json={
            "email": "alex@test.edu",
            "password": "secretpassword",
            "full_name": "Alex Chen"
        }
    )
    assert res_alex.status_code == 201
    alex_data = res_alex.json()
    assert "access_token" in alex_data
    alex_token = alex_data["access_token"]
    alex_headers = {"Authorization": f"Bearer {alex_token}"}

    # 2. Register Student B (Brenda)
    res_brenda = client.post(
        "/auth/signup",
        json={
            "email": "brenda@test.edu",
            "password": "secretpassword",
            "full_name": "Brenda Martinez"
        }
    )
    assert res_brenda.status_code == 201
    brenda_data = res_brenda.json()
    brenda_token = brenda_data["access_token"]
    brenda_headers = {"Authorization": f"Bearer {brenda_token}"}

    # 3. Register Student C (Charlie - One-way match: Teaches React, wants Python)
    res_charlie = client.post(
        "/auth/signup",
        json={
            "email": "charlie@test.edu",
            "password": "secretpassword",
            "full_name": "Charlie Kumar"
        }
    )
    assert res_charlie.status_code == 201
    charlie_data = res_charlie.json()
    charlie_token = charlie_data["access_token"]
    charlie_headers = {"Authorization": f"Bearer {charlie_token}"}

    # 4. Duplicate email error test
    res_dup = client.post(
        "/auth/signup",
        json={
            "email": "alex@test.edu",
            "password": "secretpassword",
            "full_name": "Alex Chen"
        }
    )
    assert res_dup.status_code == 400
    assert "error" in res_dup.json()

    # 5. Login Student A
    res_login = client.post(
        "/auth/login",
        json={
            "email": "alex@test.edu",
            "password": "secretpassword"
        }
    )
    assert res_login.status_code == 200
    assert "access_token" in res_login.json()

    # 6. Invalid credentials login test
    res_bad_login = client.post(
        "/auth/login",
        json={
            "email": "alex@test.edu",
            "password": "wrongpassword"
        }
    )
    assert res_bad_login.status_code == 401
    assert "error" in res_bad_login.json()

    # 7. Update Alex's Profile (Teaches Python, Wants Photoshop)
    res_up_alex = client.put(
        "/profile/me",
        headers=alex_headers,
        json={
            "bio": "CS Junior passionate about Python.",
            "skills_to_teach": [{"name": "Python", "proficiency": "Advanced"}],
            "skills_to_learn": [{"name": "Photoshop", "proficiency": "Intermediate"}],
            "availability": [
                {"day": "Saturday", "start": "18:00", "end": "20:00"}
            ]
        }
    )
    assert res_up_alex.status_code == 200
    alex_prof = res_up_alex.json()
    assert alex_prof["full_name"] == "Alex Chen"
    assert len(alex_prof["skills_to_teach"]) == 1
    assert alex_prof["skills_to_teach"][0]["name"] == "Python"
    assert len(alex_prof["availability"]) == 1
    assert alex_prof["availability"][0]["day"] == "Saturday"

    # 8. Update Brenda's Profile (Teaches Photoshop, Wants Python)
    res_up_brenda = client.put(
        "/profile/me",
        headers=brenda_headers,
        json={
            "bio": "Design Senior expert in Photoshop.",
            "skills_to_teach": [{"name": "Photoshop", "proficiency": "Expert"}],
            "skills_to_learn": [{"name": "Python", "proficiency": "Beginner"}],
            "availability": [
                {"day": "Saturday", "start": "18:00", "end": "20:00"}
            ]
        }
    )
    assert res_up_brenda.status_code == 200

    # 9. Update Charlie's Profile (Teaches React, Wants Python)
    res_up_charlie = client.put(
        "/profile/me",
        headers=charlie_headers,
        json={
            "bio": "Frontend developer.",
            "skills_to_teach": [{"name": "React", "proficiency": "Advanced"}],
            "skills_to_learn": [{"name": "Python", "proficiency": "Intermediate"}],
            "availability": [
                {"day": "Saturday", "start": "18:00", "end": "20:00"}
            ]
        }
    )
    assert res_up_charlie.status_code == 200

    # 10. Test GET /profile/me
    res_me = client.get("/profile/me", headers=alex_headers)
    assert res_me.status_code == 200
    assert res_me.json()["email"] == "alex@test.edu"

    # 11. Test Smart Matching (Alex should match Brenda with highest score & is_reciprocal=True)
    res_matches = client.get("/matches", headers=alex_headers)
    assert res_matches.status_code == 200
    matches = res_matches.json()
    assert len(matches) >= 2
    
    # Brenda should be ranked first (reciprocal match)
    assert matches[0]["student_id"] == brenda_data["profile_id"]
    assert matches[0]["is_reciprocal"] is True
    assert matches[0]["match_score"] >= 80.0
    assert any(s["name"] == "Photoshop" for s in matches[0]["skills_they_teach_you_want"])
    assert any(s["name"] == "Python" for s in matches[0]["skills_you_teach_they_want"])
    assert len(matches[0]["overlapping_availability"]) >= 1

    # Charlie is a one-way reverse match (Alex teaches what Charlie wants)
    charlie_match = next((m for m in matches if m["student_id"] == charlie_data["profile_id"]), None)
    assert charlie_match is not None
    assert charlie_match["is_reciprocal"] is False
    assert charlie_match["match_score"] < matches[0]["match_score"]

    # 12. Test GET /students/{student_id}
    res_student = client.get(f"/students/{brenda_data['profile_id']}", headers=alex_headers)
    assert res_student.status_code == 200
    student_info = res_student.json()
    assert student_info["full_name"] == "Brenda Martinez"
    assert len(student_info["skills_to_teach"]) >= 1


def test_session_lifecycle_and_rating_gamification():
    alex_token = client.post(
        "/auth/login",
        json={"email": "alex@test.edu", "password": "secretpassword"}
    ).json()["access_token"]
    alex_headers = {"Authorization": f"Bearer {alex_token}"}

    brenda_res = client.post(
        "/auth/login",
        json={"email": "brenda@test.edu", "password": "secretpassword"}
    ).json()
    brenda_token = brenda_res["access_token"]
    brenda_id = brenda_res["profile_id"]
    brenda_headers = {"Authorization": f"Bearer {brenda_token}"}

    charlie_res = client.post(
        "/auth/login",
        json={"email": "charlie@test.edu", "password": "secretpassword"}
    ).json()
    charlie_token = charlie_res["access_token"]
    charlie_id = charlie_res["profile_id"]
    charlie_headers = {"Authorization": f"Bearer {charlie_token}"}

    # 1. Alex requests session with Brenda
    res_req = client.post(
        "/sessions",
        headers=alex_headers,
        json={
            "receiver_id": brenda_id,
            "skill_name": "Photoshop",
            "day": "Saturday",
            "start": "18:00",
            "end": "20:00",
            "message": "Let's do our Photoshop & Python swap!"
        }
    )
    assert res_req.status_code == 201
    session_data = res_req.json()
    session_id = session_data["id"]
    assert session_data["status"] == "pending"
    assert session_data["skill_name"] == "Photoshop"

    # 2. Charlie requests session with Alex (to test rejection)
    res_req_charlie = client.post(
        "/sessions",
        headers=charlie_headers,
        json={
            "receiver_id": 1,  # Alex's profile ID
            "skill_name": "Python",
            "day": "Saturday",
            "start": "18:00",
            "end": "20:00",
            "message": "Hey Alex, teach me Python!"
        }
    )
    assert res_req_charlie.status_code == 201
    charlie_session_id = res_req_charlie.json()["id"]

    # 3. Test GET /sessions?status=pending
    res_pending = client.get("/sessions?status=pending", headers=brenda_headers)
    assert res_pending.status_code == 200
    assert len(res_pending.json()) >= 1

    # 4. Only Receiver can accept (Alex attempting should fail with 403)
    res_alex_accept = client.patch(
        f"/sessions/{session_id}",
        headers=alex_headers,
        json={"status": "accepted"}
    )
    assert res_alex_accept.status_code == 403
    assert "error" in res_alex_accept.json()

    # 5. Brenda accepts the session
    res_brenda_accept = client.patch(
        f"/sessions/{session_id}",
        headers=brenda_headers,
        json={"status": "accepted"}
    )
    assert res_brenda_accept.status_code == 200
    assert res_brenda_accept.json()["status"] == "accepted"

    # 6. Alex declines Charlie's session request
    res_alex_reject = client.patch(
        f"/sessions/{charlie_session_id}",
        headers=alex_headers,
        json={"status": "rejected"}
    )
    assert res_alex_reject.status_code == 200
    assert res_alex_reject.json()["status"] == "rejected"

    # 7. Test GET /sessions?status=rejected
    res_rej_list = client.get("/sessions?status=rejected", headers=charlie_headers)
    assert res_rej_list.status_code == 200
    assert any(s["id"] == charlie_session_id for s in res_rej_list.json())

    # 8. Rating before completion should fail
    res_early_rating = client.post(
        "/ratings",
        headers=alex_headers,
        json={
            "session_id": session_id,
            "score": 5,
            "comment": "Too early"
        }
    )
    assert res_early_rating.status_code == 400
    assert "error" in res_early_rating.json()

    # 9. Mark Session Complete
    res_complete = client.patch(
        f"/sessions/{session_id}/complete",
        headers=alex_headers
    )
    assert res_complete.status_code == 200
    assert res_complete.json()["status"] == "completed"

    # 10. Completed session filter check
    res_comp_list = client.get("/sessions?status=completed", headers=alex_headers)
    assert res_comp_list.status_code == 200
    assert any(s["id"] == session_id for s in res_comp_list.json())

    # 11. Alex submits 5-star rating for Brenda
    res_rating = client.post(
        "/ratings",
        headers=alex_headers,
        json={
            "session_id": session_id,
            "score": 5,
            "comment": "Awesome teaching session!"
        }
    )
    assert res_rating.status_code == 201
    rating_data = res_rating.json()
    assert rating_data["score"] == 5
    assert rating_data["comment"] == "Awesome teaching session!"

    # 12. Duplicate rating on same session should fail
    res_dup_rating = client.post(
        "/ratings",
        headers=alex_headers,
        json={
            "session_id": session_id,
            "score": 4,
            "comment": "Duplicate attempt"
        }
    )
    assert res_dup_rating.status_code == 400
    assert "error" in res_dup_rating.json()

    # 13. Invalid rating score (e.g. 6 stars) should return validation error
    res_inv_rating = client.post(
        "/ratings",
        headers=alex_headers,
        json={
            "session_id": session_id,
            "score": 6
        }
    )
    assert res_inv_rating.status_code == 422
    assert "error" in res_inv_rating.json()

    # 14. Check Brenda's updated student profile (rating = 5.0, points awarded, badges)
    res_brenda_prof = client.get(f"/students/{brenda_id}", headers=alex_headers)
    assert res_brenda_prof.status_code == 200
    b_prof = res_brenda_prof.json()
    assert b_prof["average_rating"] == 5.0
    assert b_prof["total_ratings_count"] == 1
    assert b_prof["total_sessions_completed"] >= 1
    assert len(b_prof["ratings_received"]) == 1
    assert any(b["code"] == "FIRST_SWAP" for b in b_prof["badges"])
    assert any(b["code"] == "FIVE_STAR_CLUB" for b in b_prof["badges"])

    # 15. Test Leaderboard
    res_leaderboard = client.get("/leaderboard", headers=alex_headers)
    assert res_leaderboard.status_code == 200
    leaderboard = res_leaderboard.json()
    assert len(leaderboard) >= 2
    assert leaderboard[0]["rank"] == 1
    assert "points" in leaderboard[0]
    assert "badges" in leaderboard[0]
