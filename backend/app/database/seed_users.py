from app.core.config import settings
from app.core.security import hash_password
from app.database.session import SessionLocal
from app.models import Role, User

TEST_PASSWORD = "Test1234"

TEST_USERS = [
    ("Test Director", "director@cinecrew.lk", "director_producer"),
    ("Test Team Member", "team@cinecrew.lk", "team_member"),
    ("Test Talent", "talent@cinecrew.lk", "talent"),
    ("Test Service Provider", "provider@cinecrew.lk", "service_provider"),
    ("Test Location Owner", "location@cinecrew.lk", "location_owner"),
    ("Test Sponsor", "sponsor@cinecrew.lk", "sponsor"),
    ("Test Admin", "admin@cinecrew.lk", "admin"),
]


def seed_test_users() -> None:
    if settings.APP_ENV != "development":
        print("Skipped: test users are only for development.")
        return

    db = SessionLocal()
    try:
        for full_name, email, role_name in TEST_USERS:
            if db.query(User).filter(User.email == email).first():
                continue
            role = db.query(Role).filter(Role.name == role_name).first()
            if role is None:
                print(f"Role '{role_name}' missing. Run: python -m app.database.seed")
                return
            db.add(
                User(
                    full_name=full_name,
                    email=email,
                    password_hash=hash_password(TEST_PASSWORD),
                    role_id=role.id,
                    is_verified=True,
                )
            )
        db.commit()
        print(f"Test users ready. Password for all: {TEST_PASSWORD}")
    finally:
        db.close()


if __name__ == "__main__":
    seed_test_users()