
from unittest.mock import patch
from database import SessionLocal
from ai_service import answer_match_question

db = SessionLocal()

try:
    with patch(
        "ai_service.client.models.generate_content",
        side_effect=Exception("Simulated Gemini outage")
    ):
        result = answer_match_question(
            db,
            3,
            "What is the current score and run rate?"
        )

    print("ANSWER:", result["answer"])
    print("SOURCE:", result["source"])
    print("METHOD:", result["method"])

    if result["method"] == "local_fallback":
        print("ASK THE MATCH FALLBACK TEST PASSED")
    else:
        print("ASK THE MATCH FALLBACK TEST FAILED")

finally:
    db.close()
