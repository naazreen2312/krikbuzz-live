
from pydantic import BaseModel, EmailStr, Field


class SignupRequest(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class UserResponse(BaseModel):
    id: int
    name: str
    email: EmailStr
    role: str


class AuthResponse(BaseModel):
    token: str
    user: UserResponse


# Prediction schemas

class PredictionRequest(BaseModel):
    innings: int = Field(ge=1, le=2)
    over_number: int = Field(ge=1)
    predicted_bucket: str = Field(pattern=r"^(0-5|6-10|11\+)$")


class PredictionResponse(BaseModel):
    id: int
    user_id: int
    match_id: int
    innings: int
    over_number: int
    predicted_bucket: str
    actual_runs: int | None
    points: int
# AI Match Intelligence schemas

class AskMatchRequest(BaseModel):
    question: str = Field(min_length=3, max_length=500)

class ChatMessageRequest(BaseModel):
    message: str = Field(min_length=1, max_length=500)
