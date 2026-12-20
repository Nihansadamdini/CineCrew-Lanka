from app.database.session import SessionLocal
from app.models import Category

CATEGORIES = {
    "talent": ["Actor", "Actress", "Child Artist", "Extra", "Stunt Performer", "Voice Artist", "Dancer"],
    "vendor": ["Photographer", "Videographer", "Makeup Artist", "Dress & Costume Shop", "Hair Stylist"],
    "location": ["Studio", "Private House", "Beach", "Heritage Site", "Hotel / Resort", "Outdoor / Nature"],
}


def seed_categories() -> None:
    db = SessionLocal()
    try:
        for category_type, names in CATEGORIES.items():
            for name in names:
                exists = (
                    db.query(Category)
                    .filter(Category.type == category_type, Category.name == name)
                    .first()
                )
                if not exists:
                    db.add(Category(name=name, type=category_type))
        db.commit()
        print("Categories seeded.")
    finally:
        db.close()


if __name__ == "__main__":
    seed_categories()