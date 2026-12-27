
from ai_service import generate_ball_commentary

test_ball = {
    "sequence_number": 1001,
    "innings": 1,
    "over_number": 10,
    "ball_number": 3,
    "batter": "Virat Kohli",
    "bowler": "Mitchell Starc",
    "runs": 6,
    "extras": 0,
    "extra_type": None,
    "total_runs": 6,
    "is_wicket": False,
    "wicket_type": None
}

result = generate_ball_commentary(test_ball)

print("COMMENTARY:", result["commentary"])
print("METHOD:", result["method"])
print("RUNS:", result["total_runs"])

if result["method"] == "gemini_ai":
    print("GEMINI COMMENTARY TEST PASSED")
else:
    print("FALLBACK COMMENTARY USED")
