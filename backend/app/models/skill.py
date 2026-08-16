from sqlalchemy import Column, Integer, String, ForeignKey, UniqueConstraint
from sqlalchemy.orm import relationship
from app.database import Base


class Skill(Base):
    __tablename__ = "skills"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, index=True, nullable=False)
    category = Column(String(100), nullable=True)

    teaching_profiles = relationship("TeachingSkill", back_populates="skill")
    learning_profiles = relationship("LearningSkill", back_populates="skill")
    sessions = relationship("Session", back_populates="skill")


class TeachingSkill(Base):
    __tablename__ = "teaching_skills"

    id = Column(Integer, primary_key=True, index=True)
    profile_id = Column(Integer, ForeignKey("profiles.id", ondelete="CASCADE"), nullable=False, index=True)
    skill_id = Column(Integer, ForeignKey("skills.id", ondelete="CASCADE"), nullable=False, index=True)
    proficiency_level = Column(String(50), nullable=False, default="Intermediate")

    __table_args__ = (
        UniqueConstraint("profile_id", "skill_id", name="uq_profile_teaching_skill"),
    )

    profile = relationship("Profile", back_populates="teaching_skills")
    skill = relationship("Skill", back_populates="teaching_profiles")


class LearningSkill(Base):
    __tablename__ = "learning_skills"

    id = Column(Integer, primary_key=True, index=True)
    profile_id = Column(Integer, ForeignKey("profiles.id", ondelete="CASCADE"), nullable=False, index=True)
    skill_id = Column(Integer, ForeignKey("skills.id", ondelete="CASCADE"), nullable=False, index=True)
    desired_proficiency = Column(String(50), nullable=False, default="Intermediate")

    __table_args__ = (
        UniqueConstraint("profile_id", "skill_id", name="uq_profile_learning_skill"),
    )

    profile = relationship("Profile", back_populates="learning_skills")
    skill = relationship("Skill", back_populates="learning_profiles")
