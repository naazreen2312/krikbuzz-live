
from database import SessionLocal
from models import Match


# Sample fixtures for demonstration.
# These are NOT verified real-world schedules.

FIXTURES = [
    # IPL teams
    ("Mumbai Indians", "Chennai Super Kings"),
    ("Mumbai Indians", "Sunrisers Hyderabad"),
    ("Royal Challengers Bengaluru", "Chennai Super Kings"),
    ("Kolkata Knight Riders", "Mumbai Indians"),
    ("Rajasthan Royals", "Punjab Kings"),
    ("Gujarat Titans", "Lucknow Super Giants"),
    ("Delhi Capitals", "Sunrisers Hyderabad"),
    ("Chennai Super Kings", "Rajasthan Royals"),
    ("Kolkata Knight Riders", "Punjab Kings"),
    ("Royal Challengers Bengaluru", "Gujarat Titans"),

    # International teams
    ("India", "England"),
    ("Australia", "Pakistan"),
    ("South Africa", "New Zealand"),
    ("Sri Lanka", "Bangladesh"),
    ("Afghanistan", "West Indies"),
    ("Ireland", "Zimbabwe"),
]

def main():
    db = SessionLocal()

    try:
        existing_matches = db.query(Match).all()

        existing_pairs = {
            frozenset((match.team1, match.team2))
            for match in existing_matches
        }

        added = 0
        skipped = 0

        for team1, team2 in FIXTURES:
            pair = frozenset((team1, team2))

            if pair in existing_pairs:
                skipped += 1
                continue

            match = Match(
                team1=team1,
                team2=team2,
                status="upcoming",
                overs_limit=20
            )

            db.add(match)
            existing_pairs.add(pair)
            added += 1

        db.commit()

        print("\nKRIKBUZZ LIVE - MATCH SEEDING")
        print("--------------------------------")
        print("New matches added:", added)
        print("Existing matches skipped:", skipped)
        print("Total matches now:", db.query(Match).count())
        print("--------------------------------")
        print("MATCH SEEDING COMPLETED SUCCESSFULLY")

    except Exception as error:
        db.rollback()
        print("ERROR:", error)

    finally:
        db.close()


if __name__ == "__main__":
    main()
