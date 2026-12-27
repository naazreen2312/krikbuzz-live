
from moderation_service import moderate_message

# Test a normal message
safe_result = moderate_message("India will win the match!")

print("SAFE MESSAGE:", safe_result)

# Test an inappropriate message
bad_result = moderate_message("You are an idiot!")

print("INAPPROPRIATE MESSAGE:", bad_result)

if safe_result["approved"] and not bad_result["approved"]:
    print("MODERATION TEST SUCCESSFUL")
else:
    print("MODERATION TEST FAILED")
