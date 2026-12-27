
import time
from collections import defaultdict, deque

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from moderation_service import moderate_message
from database import get_db
from models import Match, ChatMessage, User
from auth import get_current_user
from websocket_manager import manager
from schemas import AskMatchRequest, ChatMessageRequest
from ai_service import answer_match_question


router = APIRouter(
    prefix="/api/matches",
    tags=["Fan Chat"]
)


user_message_times = defaultdict(deque)

MESSAGE_LIMIT = 5
TIME_WINDOW = 10


def check_rate_limit(user_id: int):

    current_time = time.monotonic()
    message_times = user_message_times[user_id]

    while (
        message_times
        and current_time - message_times[0] > TIME_WINDOW
    ):
        message_times.popleft()

    if len(message_times) >= MESSAGE_LIMIT:
        raise HTTPException(
            status_code=429,
            detail="Too many messages. Please wait before sending another message."
        )

    message_times.append(current_time)


@router.post("/{match_id}/chat")
async def send_chat_message(
    match_id: int,
    data: ChatMessageRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    match = db.query(Match).filter(
        Match.id == match_id
    ).first()

    if not match:
        raise HTTPException(
            status_code=404,
            detail="Match not found"
        )

    message = data.message.strip()

    if not message:
        raise HTTPException(
            status_code=400,
            detail="Message cannot be empty"
        )

    check_rate_limit(current_user.id)

    moderation_result = moderate_message(message)

    if not moderation_result["approved"]:
        raise HTTPException(
            status_code=400,
            detail=moderation_result["reason"]
        )

    chat = ChatMessage(
        user_id=current_user.id,
        match_id=match_id,
        message=message,
        moderation_status="approved",
        moderation_reason=moderation_result["reason"]
    )

    db.add(chat)
    db.commit()
    db.refresh(chat)

    chat_data = {
        "id": chat.id,
        "user_id": chat.user_id,
        "match_id": chat.match_id,
        "message": chat.message,
        "moderation_status": chat.moderation_status,
        "created_at": str(chat.created_at)
    }

    await manager.broadcast(
        match_id,
        {
            "type": "chat_message",
            "data": chat_data
        }
    )

    return {
        "message": "Chat message sent successfully",
        "chat": chat_data
    }


@router.get("/{match_id}/chat")
def get_chat_messages(
    match_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    match = db.query(Match).filter(
        Match.id == match_id
    ).first()

    if not match:
        raise HTTPException(
            status_code=404,
            detail="Match not found"
        )

    messages = db.query(ChatMessage).filter(
        ChatMessage.match_id == match_id,
        ChatMessage.moderation_status == "approved"
    ).order_by(
        ChatMessage.id.asc()
    ).all()

    return [
        {
            "id": chat.id,
            "user_id": chat.user_id,
            "message": chat.message,
            "moderation_status": chat.moderation_status,
            "created_at": chat.created_at
        }
        for chat in messages
    ]


@router.post("/{match_id}/ask")
def ask_the_match(
    match_id: int,
    data: AskMatchRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    result = answer_match_question(
        db,
        match_id,
        data.question
    )

    if result is None:
        raise HTTPException(
            status_code=404,
            detail="Match not found"
        )

    return result
