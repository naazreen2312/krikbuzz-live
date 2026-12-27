
from database import SessionLocal
from models import Match

db = SessionLocal()

try:
    existing_match = db.query(Match).filter(
        Match.team1 == "India",
        Match.team2 == "Australia"
    ).first()

    if existing_match:
        print("DEMO MATCH ALREADY EXISTS")
        print("MATCH ID:", existing_match.id)
    else:
        match = Match(
            team1="India",
            team2="Australia",
            status="live",
            overs_limit=20
        )

        db.add(match)
        db.commit()
        db.refresh(match)

        print("DEMO MATCH CREATED SUCCESSFULLY")
        print("MATCH ID:", match.id)
        print("MATCH:", match.team1, "vs", match.team2)

finally:
    db.close()
