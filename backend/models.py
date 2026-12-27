
from sqlalchemy import (
    Column,
    Integer,
    String,
    DateTime,
    ForeignKey,
    UniqueConstraint
)
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship

from database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    role = Column(String(10), nullable=False, default="fan")

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )


class Match(Base):
    __tablename__ = "matches"

    id = Column(Integer, primary_key=True, index=True)
    team1 = Column(String(100), nullable=False)
    team2 = Column(String(100), nullable=False)
    status = Column(String(20), default="upcoming")
    overs_limit = Column(Integer, default=20)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    balls = relationship("Ball", back_populates="match")


class Ball(Base):
    __tablename__ = "balls"

    id = Column(Integer, primary_key=True, index=True)

    match_id = Column(
        Integer,
        ForeignKey("matches.id"),
        nullable=False
    )

    sequence_number = Column(Integer, nullable=False)
    innings = Column(Integer, nullable=False)
    over_number = Column(Integer, nullable=False)
    ball_number = Column(Integer, nullable=False)

    batter = Column(String(100), nullable=False)
    bowler = Column(String(100), nullable=False)

    runs = Column(Integer, default=0)
    extras = Column(Integer, default=0)
    extra_type = Column(String(20), nullable=True)
    total_runs = Column(Integer, default=0)

    is_wicket = Column(Integer, default=0)
    wicket_type = Column(String(30), nullable=True)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    match = relationship("Match", back_populates="balls")

    __table_args__ = (
        UniqueConstraint(
            "match_id",
            "sequence_number",
            name="unique_match_ball_sequence"
        ),
    )


class Prediction(Base):
    __tablename__ = "predictions"

    id = Column(Integer, primary_key=True, index=True)

    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False
    )

    match_id = Column(
        Integer,
        ForeignKey("matches.id"),
        nullable=False
    )

    innings = Column(Integer, nullable=False)
    over_number = Column(Integer, nullable=False)

    predicted_bucket = Column(String(10), nullable=False)

    actual_runs = Column(Integer, nullable=True)
    points = Column(Integer, default=0)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    __table_args__ = (
        UniqueConstraint(
            "user_id",
            "match_id",
            "innings",
            "over_number",
            name="unique_user_over_prediction"
        ),
    )
class ChatMessage(Base):
    __tablename__ = "chat_messages"

    id = Column(Integer, primary_key=True, index=True)

    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False
    )

    match_id = Column(
        Integer,
        ForeignKey("matches.id"),
        nullable=False
    )

    message = Column(String(500), nullable=False)

    moderation_status = Column(
        String(20),
        default="approved",
        nullable=False
    )

    moderation_reason = Column(String(255), nullable=True)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )