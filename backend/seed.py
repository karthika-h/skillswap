"""
Database Seeder Script for SkillSwap Backend.
Populates initial skills, realistic student users with reciprocal matching profiles,
availability slots, sample sessions, ratings, and gamification points.
"""

from datetime import datetime, timezone
from app.database import engine, Base, SessionLocal
from app.models.user import User
from app.models.profile import Profile
from app.models.skill import Skill, TeachingSkill, LearningSkill
from app.models.availability import Availability
from app.models.session import Session
from app.models.rating import Rating
from app.models.gamification import PointTransaction, Badge, UserBadge
from app.core.security import hash_password
from app.services.gamification_service import ensure_initial_badges, check_and_award_badges


def seed_database():
    print("Initializing database tables...")
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()
    try:
        # Check if already seeded
        if db.query(User).count() > 0:
            print("Database already contains users. Clearing old data for clean seed...")
            db.query(UserBadge).delete()
            db.query(PointTransaction).delete()
            db.query(Rating).delete()
            db.query(Session).delete()
            db.query(Availability).delete()
            db.query(TeachingSkill).delete()
            db.query(LearningSkill).delete()
            db.query(Skill).delete()
            db.query(Profile).delete()
            db.query(User).delete()
            db.commit()

        # 1. Seed Badges
        print("Seeding badges...")
        ensure_initial_badges(db)

        # 2. Master Skills
        print("Seeding skills...")
        skill_catalog = {
            "python": "Programming",
            "photoshop": "Design",
            "react": "Programming",
            "ui/ux design": "Design",
            "machine learning": "Data Science",
            "data structures": "Computer Science",
            "spanish language": "Languages",
            "guitar": "Music",
            "public speaking": "Soft Skills",
            "graphic design": "Design",
        }
        
        skills_map = {}
        for name, category in skill_catalog.items():
            skill = Skill(name=name, category=category)
            db.add(skill)
            skills_map[name] = skill
        db.flush()

        # 3. Create Sample Students
        print("Seeding student profiles...")
        default_pwd = hash_password("password123")

        students_data = [
            {
                "email": "alex@student.edu",
                "full_name": "Alex Chen",
                "bio": "CS junior passionate about backend systems, Python, and looking to learn digital art & design.",
                "avatar_url": "https://api.dicebear.com/7.x/avataaars/svg?seed=Alex",
                "college_or_dept": "Computer Science",
                "points": 70,
                "teach": [("python", "Advanced"), ("data structures", "Intermediate")],
                "learn": [("photoshop", "Intermediate")],
                "avail": [
                    {"day": "Saturday", "start": "18:00", "end": "20:00"},
                    {"day": "Sunday", "start": "14:00", "end": "16:00"}
                ]
            },
            {
                "email": "brenda@student.edu",
                "full_name": "Brenda Martinez",
                "bio": "Digital Media & Graphic Design senior. Master in Photoshop & Figma. Excited to learn Python for automation.",
                "avatar_url": "https://api.dicebear.com/7.x/avataaars/svg?seed=Brenda",
                "college_or_dept": "Design & Media",
                "points": 95,
                "teach": [("photoshop", "Expert"), ("graphic design", "Advanced")],
                "learn": [("python", "Beginner")],
                "avail": [
                    {"day": "Saturday", "start": "18:00", "end": "20:00"},
                    {"day": "Tuesday", "start": "19:00", "end": "21:00"}
                ]
            },
            {
                "email": "charlie@student.edu",
                "full_name": "Charlie Kumar",
                "bio": "Frontend enthusiast. Building React apps and keen to master Python data structures.",
                "avatar_url": "https://api.dicebear.com/7.x/avataaars/svg?seed=Charlie",
                "college_or_dept": "Software Engineering",
                "points": 45,
                "teach": [("react", "Advanced"), ("ui/ux design", "Intermediate")],
                "learn": [("python", "Intermediate")],
                "avail": [
                    {"day": "Saturday", "start": "18:30", "end": "20:00"},
                    {"day": "Friday", "start": "17:00", "end": "19:00"}
                ]
            },
            {
                "email": "diana@student.edu",
                "full_name": "Diana Prince",
                "bio": "AI Researcher and graduate student. Teaching ML algorithms and looking for UI/UX mentorship.",
                "avatar_url": "https://api.dicebear.com/7.x/avataaars/svg?seed=Diana",
                "college_or_dept": "Artificial Intelligence Lab",
                "points": 120,
                "teach": [("machine learning", "Expert"), ("python", "Expert")],
                "learn": [("ui/ux design", "Advanced")],
                "avail": [
                    {"day": "Saturday", "start": "10:00", "end": "12:00"},
                    {"day": "Sunday", "start": "15:00", "end": "17:00"}
                ]
            },
            {
                "email": "evan@student.edu",
                "full_name": "Evan Wright",
                "bio": "Acoustic guitarist and native Spanish speaker exploring computer programming.",
                "avatar_url": "https://api.dicebear.com/7.x/avataaars/svg?seed=Evan",
                "college_or_dept": "Humanities & Arts",
                "points": 30,
                "teach": [("guitar", "Advanced"), ("spanish language", "Expert")],
                "learn": [("data structures", "Beginner")],
                "avail": [
                    {"day": "Wednesday", "start": "18:00", "end": "20:00"}
                ]
            },
        ]

        profiles_created = {}

        for item in students_data:
            user = User(
                email=item["email"],
                hashed_password=default_pwd
            )
            db.add(user)
            db.flush()

            profile = Profile(
                user_id=user.id,
                full_name=item["full_name"],
                bio=item["bio"],
                avatar_url=item["avatar_url"],
                college_or_dept=item["college_or_dept"],
                points=item["points"]
            )
            db.add(profile)
            db.flush()
            profiles_created[item["email"]] = profile

            # Add teaching skills
            for sname, prof in item["teach"]:
                ts = TeachingSkill(
                    profile_id=profile.id,
                    skill_id=skills_map[sname].id,
                    proficiency_level=prof
                )
                db.add(ts)

            # Add learning skills
            for sname, prof in item["learn"]:
                ls = LearningSkill(
                    profile_id=profile.id,
                    skill_id=skills_map[sname].id,
                    desired_proficiency=prof
                )
                db.add(ls)

            # Add availability
            for av in item["avail"]:
                avail = Availability(
                    profile_id=profile.id,
                    day=av["day"],
                    start_time=av["start"],
                    end_time=av["end"]
                )
                db.add(avail)

        db.flush()

        # 4. Create Sample Sessions & Rating between Alex and Brenda
        print("Seeding sample completed session & ratings...")
        alex_prof = profiles_created["alex@student.edu"]
        brenda_prof = profiles_created["brenda@student.edu"]
        charlie_prof = profiles_created["charlie@student.edu"]

        # Completed session: Brenda taught Photoshop to Alex
        session_1 = Session(
            requester_id=alex_prof.id,
            receiver_id=brenda_prof.id,
            skill_id=skills_map["photoshop"].id,
            day="Saturday",
            start_time="18:00",
            end_time="20:00",
            message="Hey Brenda! Would love to get started with Photoshop basics.",
            status="completed",
            completed_at=datetime.now(timezone.utc)
        )
        db.add(session_1)
        db.flush()

        alex_prof.total_sessions_completed = 1
        brenda_prof.total_sessions_completed = 1

        # Alex rates Brenda 5 stars
        rating_1 = Rating(
            session_id=session_1.id,
            rater_id=alex_prof.id,
            rated_user_id=brenda_prof.id,
            score=5,
            comment="Brenda is an incredible teacher! Explained layers and masking clearly in 2 hours.",
            created_at=datetime.now(timezone.utc)
        )
        db.add(rating_1)
        brenda_prof.average_rating = 5.0
        brenda_prof.total_ratings_count = 1

        # Pending session: Charlie requests React swap from Alex
        session_2 = Session(
            requester_id=charlie_prof.id,
            receiver_id=alex_prof.id,
            skill_id=skills_map["python"].id,
            day="Saturday",
            start_time="18:30",
            end_time="20:00",
            message="Hi Alex, I'd like to learn Python backend basics from you!",
            status="pending"
        )
        db.add(session_2)

        db.flush()

        # Check badges for all profiles
        for p in profiles_created.values():
            check_and_award_badges(db, p)

        db.commit()
        print("Database seeded successfully with realistic student skill swap data!")

    except Exception as e:
        db.rollback()
        print(f"Error seeding database: {e}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    seed_database()
