
from database import SessionLocal
from ai_service import answer_match_question

db = SessionLocal()

try:
    result = answer_match_question(
        db,
        3,
        "What is the current score and run rate?"
    )

    print("QUESTION:", result["question"])
    print("ANSWER:", result["answer"])
    print("SOURCE:", result["source"])
    print("METHOD:", result["method"])

    if result["source"] == "stored_match_data" and result["answer"]:
        print("ASK THE MATCH TEST PASSED")
    else:
        print("ASK THE MATCH TEST FAILED")

finally:
    db.close()
