from typing import List, Dict, Tuple
from sqlalchemy.orm import Session as DBSession
from app.models.profile import Profile
from app.schemas.match import MatchedStudent
from app.schemas.skill import SkillItem
from app.schemas.common import AvailabilitySlot

PROFICIENCY_WEIGHTS: Dict[str, int] = {
    "beginner": 1,
    "intermediate": 2,
    "advanced": 3,
    "expert": 4,
}


def time_to_minutes(time_str: str) -> int:
    """Convert 'HH:MM' string to total minutes from midnight."""
    try:
        parts = time_str.strip().split(":")
        hours = int(parts[0])
        minutes = int(parts[1]) if len(parts) > 1 else 0
        return hours * 60 + minutes
    except Exception:
        return 0


def minutes_to_time(minutes: int) -> str:
    """Convert minutes from midnight back to 'HH:MM' string."""
    hours = (minutes // 60) % 24
    mins = minutes % 60
    return f"{hours:02d}:{mins:02d}"


def calculate_availability_overlap(
    avail_a: list,
    avail_b: list
) -> Tuple[List[AvailabilitySlot], float]:
    """Find overlapping time slots between two students on identical days."""
    overlapping_slots = []
    
    for slot_a in avail_a:
        day_a = slot_a.day.strip().lower()
        start_a = time_to_minutes(slot_a.start_time)
        end_a = time_to_minutes(slot_a.end_time)

        for slot_b in avail_b:
            day_b = slot_b.day.strip().lower()
            if day_a != day_b:
                continue

            start_b = time_to_minutes(slot_b.start_time)
            end_b = time_to_minutes(slot_b.end_time)

            overlap_start = max(start_a, start_b)
            overlap_end = min(end_a, end_b)

            # Valid if overlap is at least 30 minutes
            if (overlap_end - overlap_start) >= 30:
                overlapping_slots.append(
                    AvailabilitySlot(
                        day=slot_a.day.strip().capitalize(),
                        start=minutes_to_time(overlap_start),
                        end=minutes_to_time(overlap_end)
                    )
                )

    # 10 points per overlapping slot, capped at 20 points
    score = min(20.0, len(overlapping_slots) * 10.0)
    return overlapping_slots, score


def find_matches_for_profile(db: DBSession, current_profile: Profile) -> List[MatchedStudent]:
    """
    Rule-based reciprocal matching engine.
    
    Evaluates:
    1. Reciprocal vs One-way Skill Overlap (Max 45 pts)
    2. Proficiency Compatibility (Max 15 pts)
    3. Availability Overlap (Max 20 pts)
    4. Teacher Rating & Reputation (Max 20 pts)
    """
    # 1. Map Current User's skills
    teach_a_map = {
        ts.skill.name.lower(): ts.proficiency_level
        for ts in current_profile.teaching_skills if ts.skill
    }
    learn_a_map = {
        ls.skill.name.lower(): ls.desired_proficiency
        for ls in current_profile.learning_skills if ls.skill
    }

    # Fetch all candidate profiles (excluding current user)
    candidates = db.query(Profile).filter(Profile.id != current_profile.id).all()
    
    matched_results: List[MatchedStudent] = []

    for cand in candidates:
        teach_b_map = {
            ts.skill.name.lower(): ts.proficiency_level
            for ts in cand.teaching_skills if ts.skill
        }
        learn_b_map = {
            ls.skill.name.lower(): ls.desired_proficiency
            for ls in cand.learning_skills if ls.skill
        }

        # Shared skills analysis
        # Candidate B teaches what A wants
        b_teaches_a_wants = set(teach_b_map.keys()) & set(learn_a_map.keys())
        # A teaches what Candidate B wants
        a_teaches_b_wants = set(teach_a_map.keys()) & set(learn_b_map.keys())

        # If absolutely no skill connection in either direction, skip
        if not b_teaches_a_wants and not a_teaches_b_wants:
            continue

        is_reciprocal = bool(b_teaches_a_wants and a_teaches_b_wants)

        # 1. Skill Overlap Score (Max 45)
        skill_score = 0.0
        if is_reciprocal:
            overlap_count = len(b_teaches_a_wants) + len(a_teaches_b_wants)
            skill_score = min(45.0, 42.0 + max(0, overlap_count - 2) * 1.5)
        elif b_teaches_a_wants:
            # One-way: candidate can teach what user wants
            skill_score = min(20.0, 15.0 + (len(b_teaches_a_wants) - 1) * 5.0)
        else:
            # One-way: user can teach what candidate wants
            skill_score = 10.0

        # 2. Proficiency Compatibility Score (Max 15)
        prof_score = 0.0
        if b_teaches_a_wants:
            scores_for_skills = []
            for skill_name in b_teaches_a_wants:
                b_level = PROFICIENCY_WEIGHTS.get(teach_b_map.get(skill_name, "").lower(), 2)
                a_target = PROFICIENCY_WEIGHTS.get(learn_a_map.get(skill_name, "").lower(), 2)
                if b_level >= a_target:
                    scores_for_skills.append(15.0)
                elif b_level == a_target - 1:
                    scores_for_skills.append(8.0)
                else:
                    scores_for_skills.append(3.0)
            prof_score = max(scores_for_skills) if scores_for_skills else 0.0
        else:
            prof_score = 5.0

        # 3. Availability Overlap Score (Max 20)
        overlapping_slots, avail_score = calculate_availability_overlap(
            current_profile.availabilities,
            cand.availabilities
        )

        # 4. Teacher Rating & Reputation Score (Max 20)
        if cand.total_ratings_count > 0:
            rating_score = min(20.0, (cand.average_rating / 5.0) * 20.0)
        else:
            # Neutral baseline for new peers
            rating_score = 14.0

        # Total Match Score
        total_score = min(100.0, skill_score + prof_score + avail_score + rating_score)
        total_score = round(total_score, 1)

        # Form lists for response
        skills_they_teach_you_want = [
            SkillItem(name=s.title(), proficiency=teach_b_map[s])
            for s in b_teaches_a_wants
        ]
        skills_you_teach_they_want = [
            SkillItem(name=s.title(), proficiency=teach_a_map[s])
            for s in a_teaches_b_wants
        ]
        all_shared = list({s.title() for s in (b_teaches_a_wants | a_teaches_b_wants)})

        matched_results.append(
            MatchedStudent(
                student_id=cand.id,
                full_name=cand.full_name,
                bio=cand.bio,
                avatar_url=cand.avatar_url,
                college_or_dept=cand.college_or_dept,
                match_score=total_score,
                is_reciprocal=is_reciprocal,
                shared_skills=all_shared,
                skills_they_teach_you_want=skills_they_teach_you_want,
                skills_you_teach_they_want=skills_you_teach_they_want,
                overlapping_availability=overlapping_slots,
                teacher_rating=round(cand.average_rating, 2),
                total_ratings_count=cand.total_ratings_count
            )
        )

    # Sort descending by match_score, then reciprocal matches first, then rating
    matched_results.sort(
        key=lambda m: (m.match_score, m.is_reciprocal, m.teacher_rating),
        reverse=True
    )

    return matched_results
