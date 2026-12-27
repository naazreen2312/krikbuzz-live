
import time
from routes_chat import check_rate_limit
from fastapi import HTTPException

user_id = 1000

try:
    for i in range(5):
        check_rate_limit(user_id)

    print("FIRST 5 MESSAGES: ALLOWED")

    try:
        check_rate_limit(user_id)
        print("ERROR: SIXTH MESSAGE ALLOWED")
    except HTTPException as e:
        print("SIXTH MESSAGE STATUS:", e.status_code)

    print("WAITING FOR RATE LIMIT WINDOW...")
    time.sleep(10.5)

    check_rate_limit(user_id)

    print("MESSAGE AFTER 10 SECONDS: ALLOWED")
    print("RATE LIMIT RECOVERY TEST SUCCESSFUL")

except Exception as e:
    print("TEST FAILED:", e)
