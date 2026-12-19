import random
import sys
from pathlib import Path

# Allow importing from backend/app regardless of where the script is executed
ROOT_DIR = Path(__file__).resolve().parents[2]
BACKEND_DIR = ROOT_DIR / "backend"
sys.path.insert(0, str(BACKEND_DIR))

from app.database.session import SessionLocal
from app.models.role import Role
from app.models.user import User
from app.models.talent import TalentProfile, GenderEnum, Photo, PhotoEntityType
from app.services.talent_service import calculate_completion

FIRST_NAMES_MALE = [
    "Kasun", "Nuwan", "Chaminda", "Ruwan", "Dilshan", "Tharindu", "Kavindu",
    "Chathura", "Isuru", "Lahiru", "Dinesh", "Mahesh", "Suresh", "Pradeep",
    "Asanka", "Roshan", "Janaka", "Sanjeewa", "Aravinda", "Nimal", "Rohan",
    "Shihan", "Damith", "Harsha", "Manjula"
]

FIRST_NAMES_FEMALE = [
    "Nethmi", "Kavindi", "Sanduni", "Hiruni", "Tharushi", "Chamari", "Nadeesha",
    "Dilini", "Sachini", "Anushka", "Ishara", "Madhavi", "Shanika", " Gayani",
    "Chathurika", "Upeksha", "Pooja", "Dinakshie", "Yureni", "Shalani",
    "Udari", "Niranjani", "Menaka", "Samadhi", "hashini"
]

LAST_NAMES = [
    "Perera", "Fernando", "Silva", "De Silva", "Bandara", "Jayawardena",
    "Wickramasinghe", "Dissanayake", "Ranasinghe", "Gunasekara", "Weerasinghe",
    "Rajapaksa", "Herath", "Kumara", "Pathirana", "Ekanayake", "Senanayake",
    "Amarasinghe", "Karunaratne", "Abeywickrama", "Mendis", "Peiris",
    "Gunawardena", "Liyanage", "Subasinghe"
]

DISTRICTS = [
    "Colombo", "Gampaha", "Kalutara", "Kandy", "Galle", "Matara",
    "Kurunegala", "Negombo", "Anuradhapura", "Jaffna", "Batticaloa",
    "Nuwara Eliya", "Ratnapura", "Badulla", "Matale"
]

LANGUAGE_SETS = [
    ["Sinhala", "English"],
    ["Sinhala"],
    ["Tamil", "English"],
    ["Sinhala", "Tamil", "English"],
    ["Tamil", "Sinhala"],
    ["English", "Sinhala"],
]

SKILLS_POOL = [
    "Method Acting", "Voice Acting", "Stage Theater", "Stunts & Action",
    "Kandyan Dance", "Contemporary Dance", "Bharatanatyam", "Singing",
    "Martial Arts", "Horse Riding", "Swimming", "Guitar", "Drums",
    "Improvisation", "Comedy", "Dialect Coaching", "Dubbing", "Modeling"
]

BIOS = [
    "Versatile screen and stage performer experienced in Sinhala teledramas, commercial advertisements, and independent short films.",
    "Trained theater actor with strong emotional range, physical stamina for action sequences, and bilingual script delivery.",
    "Expressive performer specializing in character-driven drama, period pieces, and commercial brand campaigns across Sri Lanka.",
    "Dynamic young talent skilled in dance, improvisation, and contemporary cinema storytelling with strong on-camera presence.",
    "Experienced voice-over artist and dramatic actor with background in national stage productions and feature films."
]

PAST_WORKS = [
    "Lead role in 'Nil Diya' (ITN Teledrama); TV commercials for Dialog & Keells; Featured in Colombo International Film Festival short.",
    "Supporting cast in 'Sanda Eliya' feature film; National Youth Drama Festival award nominee; Corporate brand films.",
    "Main cast in Rupavahini drama series; Music video appearances; Voice-over artist for radio and animated series.",
    "Independent short film 'Monsoon Echoes'; Commercial campaigns for Sri Lankan banks and telecom brands.",
    "Theater productions at Lionel Wendt & Tower Hall; Supporting roles in Sirasa TV and Swarnavahini teledramas."
]

def seed_50_talents():
    db = SessionLocal()
    random.seed(42)  # Reproducible dataset for team consistency

    try:
        talent_role = db.query(Role).filter(Role.name == "talent").first()
        if not talent_role:
            talent_role = Role(name="talent")
            db.add(talent_role)
            db.commit()
            db.refresh(talent_role)

        created_count = 0

        for idx in range(1, 51):
            email = f"talent{idx:02d}@cinecrew.lk"
            existing_user = db.query(User).filter(User.email == email).first()
            if existing_user:
                continue

            is_male = idx % 2 == 1
            if idx == 49:
                gender = GenderEnum.NON_BINARY
            elif is_male:
                gender = GenderEnum.MALE
            else:
                gender = GenderEnum.FEMALE

            first = (
                FIRST_NAMES_MALE[(idx // 2) % len(FIRST_NAMES_MALE)].strip()
                if is_male
                else FIRST_NAMES_FEMALE[(idx // 2) % len(FIRST_NAMES_FEMALE)].strip()
            ).capitalize()
            last = LAST_NAMES[idx % len(LAST_NAMES)]
            full_name = f"{first} {last}"

            user = User(
                email=email,
                full_name=full_name,
                password_hash="$2b$12$syntheticseedpasswordhash000000000000000000000",
                role_id=talent_role.id,
                is_active=True,
                is_verified=(idx % 3 != 0),
            )
            db.add(user)
            db.commit()
            db.refresh(user)

            age_min = random.randint(18, 48)
            age_max = age_min + random.randint(4, 10)
            height_cm = round(random.uniform(155.0, 186.0) if is_male else random.uniform(150.0, 174.0), 1)
            district = DISTRICTS[idx % len(DISTRICTS)]
            languages = LANGUAGE_SETS[idx % len(LANGUAGE_SETS)]
            skills = random.sample(SKILLS_POOL, k=random.randint(3, 5))
            exp_years = random.randint(0, 14)

            profile = TalentProfile(
                user_id=user.id,
                stage_name=full_name,
                gender=gender,
                age_min=age_min,
                age_max=age_max,
                height_cm=height_cm,
                district=district,
                languages=languages,
                skills=skills,
                bio=BIOS[idx % len(BIOS)],
                experience_years=exp_years,
                past_work=PAST_WORKS[idx % len(PAST_WORKS)],
                public_email=email if idx % 2 == 0 else None,
                public_phone=f"+9477{1000000 + idx * 137}" if idx % 3 != 0 else None,
                is_verified=(idx % 3 != 0),
                is_active=True,
            )
            profile.profile_completion = calculate_completion(profile, photo_count=1)

            db.add(profile)
            db.commit()
            db.refresh(profile)

            # Attach 1 primary placeholder headshot photo so directory cards render cleanly
            photo = Photo(
                uploaded_by=user.id,
                entity_type=PhotoEntityType.TALENT,
                entity_id=profile.id,
                file_url=f"https://ui-avatars.com{first}+{last}&size=400&background=random",
                file_name=f"talent_{idx:02d}_headshot.png",
                mime_type="image/png",
                file_size_bytes=24500,
                caption=f"{full_name} - Primary Headshot",
                is_primary=True,
                display_order=0,
            )
            db.add(photo)
            db.commit()
            created_count += 1

        print(f"Successfully seeded {created_count} synthetic Sri Lankan talent profiles!")
    finally:
        db.close()

if __name__ == "__main__":
    seed_50_talents()