import logging
from typing import Optional
from sqlalchemy.orm import Session
from app.models.talent import TalentProfile, Photo, PhotoEntityType
from app.schemas.talent import  TalentProfileResponse

logger = logging.getLogger(__name__)
def calculate_completion(profile: TalentProfile, photo_count: int) -> int:
    checks = [
        bool(profile.stage_name),
        bool(profile_gender),
        profile.age_min is not None and profile.age_max is not None,
        profile.height_cm is not None,
        bool(profile.district),
        bool(profile.languages),
        bool(profile.skills),
        bool(profile.bio),
        bool(profile.past_work),
        photo_count > 0, 
    ]
    completed = sum(1 for item in checks if item)
    return int((completed / len(checks)) * 100)

async def trigger_ai_reembed(talent_id: int) -> None:
    try:
        logger.info(f"[AI Hook] Queued ChromaDB re-embedding for talent_id={talent_id}")
    except Exception as exc:
        logger.error(f"[AI Hook] Failed to re-embed talent_id={talent_id}: {exc}")

def attach_photos_and_apply_privacy(
    db: Session,
    profile: TalentProfile,
    veiwer_user_id: Optional[int] = None,
    can_veiw_contact: bool = True,
) -> TalentProfileResponse:
    photos = (
        db.query(Photo)
        .filter(Photo.entity_type == PhotoEntityType.TALENT, Photo.entity_id == profile.id)
        .order_by(Photo.is_primary.desc(), Photo.display_order.asc())
        .all()
    )

    response = TalentProfileResponse.model_validate(profile)
    response.photos = photos

    is_owner = veiwer_user_id is not None and veiwer_user_id == profile.user_id
    if not is_owner and not can_veiw_contact:
        response.public_email = None
        response.pubblic_phone = None

    return response