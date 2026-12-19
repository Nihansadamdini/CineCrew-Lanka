from app.database.session import SessionLocal
from app.models import Role

ROLES = [
    ("director_producer", "Creates productions, searches talent, uses AI casting, sends bookings"),
    ("team_member", "Production team member added by a director, works on board tasks"),
    ("talent", "Actors and actresses"),
    ("service_provider", "Photographers, videographers, makeup artists, dress shops"),
    ("location_owner", "Lists locations and responds to booking requests"),
    ("sponsor", "Lists offers and receives enquiries"),
    ("admin", "Manages users, roles, categories, verification and logs"),
]


def seed_roles() -> None:
    db = SessionLocal()
    try:
        for name, description in ROLES:
            if not db.query(Role).filter(Role.name == name).first():
                db.add(Role(name=name, description=description))
        db.commit()
        print("Roles seeded.")
    finally:
        db.close()


if __name__ == "__main__":
    seed_roles()