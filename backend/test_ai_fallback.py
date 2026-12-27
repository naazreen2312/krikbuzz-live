
from unittest.mock import patch
from ai_service import generate_ball_commentary

test_ball = {
    "sequence_number": 1002,
    "innings": 1,
    "over_number": 10,
    "ball_number": 4,
    "batter": "Virat Kohli",
    "bowler": "Mitchell Starc",
    "runs": 4,
    "extras": 0,
    "extra_type": None,
    "total_runs": 4,
    "is_wicket": False,
    "wicket_type": None
}

with patch(
    "ai_service.client.models.generate_content",
    side_effect=Exception("Simulated Gemini outage")
):
    result = generate_ball_commentary(test_ball)

print("COMMENTARY:", result["commentary"])
print("METHOD:", result["method"])
print("RUNS:", result["total_runs"])

if result["method"] == "local_fallback":
    print("AI FALLBACK TEST PASSED")
else:
    print("AI FALLBACK TEST FAILED")
