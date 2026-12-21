import io
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import joinedload, sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import app
from app.database.session import Base, get_db
from app.core.dependencies import get_current_user, get_optional_user
from app.models.role import Role
from app.models.user import User
from app.models import talent as _talent_models  # noqa: F401

# Isolated in-memory SQLite test database
SQLALCHEMY_TEST_URL = "sqlite://"
engine = create_engine(
    SQLALCHEMY_TEST_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base.metadata.create_all(bind=engine)

def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()

@pytest.fixture(autouse=True)
def reset_database():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    talent_role = Role(id=1, name="talent")
    director_role = Role(id=2, name="director")
    db.add_all([talent_role, director_role])
    db.commit()

    talent_user = User(
        id=1,
        email="actor@cinecrew.lk",
        full_name="Kasun Perera",
        password_hash="hashed",
        role_id=1,
        is_active=True,
        is_verified=True,
    )
    director_user = User(
        id=2,
        email="director@cinecrew.lk",
        full_name="Nimal Silva",
        password_hash="hashed",
        role_id=2,
        is_active=True,
        is_verified=True,
    )
    db.add_all([talent_user, director_user])
    db.commit()
    db.close()
    yield

app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)

def set_active_user(user_id: int | None):
    if user_id is None:
        app.dependency_overrides[get_optional_user] = lambda: None
        return

    def _get_user():
        db = TestingSessionLocal()
        try:
            return db.query(User).options(joinedload(User.role)).filter(User.id == user_id).first()
        finally:
            db.close()

    app.dependency_overrides[get_current_user] = _get_user
    app.dependency_overrides[get_optional_user] = _get_user

SAMPLE_TALENT_PAYLOAD = {
    "stage_name": "Kasun Perera",
    "gender": "Male",
    "age_min": 24,
    "age_max": 32,
    "height_cm": 176.5,
    "district": "Colombo",
    "languages": ["Sinhala", "English"],
    "skills": ["Method Acting", "Stunts"],
    "bio": "Experienced stage and screen actor.",
    "experience_years": 5,
    "past_work": "Lead role in Colombo short film.",
    "public_email": "kasun.public@cinecrew.lk",
    "public_phone": "+94771234567",
}

def test_create_and_fetch_own_talent_profile():
    set_active_user(1)
    res = client.post("/api/v1/talents/", json=SAMPLE_TALENT_PAYLOAD)
    assert res.status_code == 201
    data = res.json()
    assert data["stage_name"] == "Kasun Perera"
    assert data["profile_completion"] == 90  # 100% once a photo is uploaded
    assert data["public_email"] == "kasun.public@cinecrew.lk"

    # Duplicate creation by the same user must return 400
    dup = client.post("/api/v1/talents/", json=SAMPLE_TALENT_PAYLOAD)
    assert dup.status_code == 400

def test_pdpa_contact_masking_for_public_vs_director():
    set_active_user(1)
    created = client.post("/api/v1/talents/", json=SAMPLE_TALENT_PAYLOAD).json()
    talent_id = created["id"]

    # Unauthenticated visitor: contact info must be masked
    set_active_user(None)
    public_res = client.get(f"/api/v1/talents/{talent_id}")
    assert public_res.status_code == 200
    assert public_res.json()["public_email"] is None
    assert public_res.json()["public_phone"] is None

    # Verified Director: contact info must be visible
    set_active_user(2)
    director_res = client.get(f"/api/v1/talents/{talent_id}")
    assert director_res.status_code == 200
    assert director_res.json()["public_email"] == "kasun.public@cinecrew.lk"
    assert director_res.json()["public_phone"] == "+94771234567"

def test_update_talent_profile_and_invalid_age_range():
    set_active_user(1)
    client.post("/api/v1/talents/", json=SAMPLE_TALENT_PAYLOAD)

    # Valid partial update
    update_res = client.put("/api/v1/talents/me", json={"district": "Kandy", "experience_years": 7})
    assert update_res.status_code == 200
    assert update_res.json()["district"] == "Kandy"
    assert update_res.json()["experience_years"] == 7

    # Invalid age range (age_max < age_min) should fail validation (422)
    bad_payload = {**SAMPLE_TALENT_PAYLOAD, "age_min": 35, "age_max": 25}
    bad_res = client.post("/api/v1/talents/", json=bad_payload)
    assert bad_res.status_code == 422

def test_photo_upload_reaches_100_percent_completion_and_deletes(tmp_path, monkeypatch):
    import app.services.photo_service as photo_svc
    monkeypatch.setattr(photo_svc, "UPLOAD_BASE_DIR", tmp_path)

    set_active_user(1)
    profile = client.post("/api/v1/talents/", json=SAMPLE_TALENT_PAYLOAD).json()
    talent_id = profile["id"]
    assert profile["profile_completion"] == 90

    # Upload a valid PNG file
    fake_png = io.BytesIO(b"\x89PNG\r\n\x1a\nfakeimagebytes")
    upload_res = client.post(
        "/api/v1/photos/upload",
        data={"entity_type": "talent", "entity_id": str(talent_id), "caption": "Headshot"},
        files={"file": ("headshot.png", fake_png, "image/png")},
    )
    assert upload_res.status_code == 201
    photo_id = upload_res.json()["id"]
    assert upload_res.json()["is_primary"] is True

    # Profile completion should now reach 100%
    me_res = client.get("/api/v1/talents/me")
    assert me_res.json()["profile_completion"] == 100

    # Delete photo and verify removal
    del_res = client.delete(f"/api/v1/photos/{photo_id}")
    assert del_res.status_code == 204
    list_res = client.get(f"/api/v1/photos/talent/{talent_id}")
    assert list_res.json() == []