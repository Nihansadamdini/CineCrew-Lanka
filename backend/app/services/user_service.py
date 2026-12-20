import secrets
from collections.abc import Callable

from sqlalchemy.orm import Session

from app.core.security import hash_password
from app.models import Consent, PasswordResetToken, PrivacySetting, User

DEFAULT_CONTACT_VISIBILITY = "after_booking"

# Other modules add their own cleanup here (delete profile, photos, shortlists...).
# Each hook is called as hook(db, user_id) when an account is deleted.
ACCOUNT_DELETION_HOOKS: list[Callable[[Session, int], None]] = []


def get_or_create_privacy(db: Session, user_id: int) -> PrivacySetting:
    setting = db.get(PrivacySetting, user_id)
    if setting is None:
        setting = PrivacySetting(user_id=user_id, contact_visibility=DEFAULT_CONTACT_VISIBILITY)
        db.add(setting)
        db.commit()
        db.refresh(setting)
    return setting


def get_contact_visibility(db: Session, user_id: int) -> str:
    """For other modules: 'public', 'after_booking' or 'hidden'."""
    return get_or_create_privacy(db, user_id).contact_visibility


def anonymize_user(db: Session, user: User) -> None:
    """Deletes personal data but keeps the row, so productions/bookings made by this
    user do not break (foreign keys stay valid)."""
    for hook in ACCOUNT_DELETION_HOOKS:
        hook(db, user.id)

    db.query(Consent).filter(Consent.user_id == user.id).delete()
    db.query(PrivacySetting).filter(PrivacySetting.user_id == user.id).delete()
    db.query(PasswordResetToken).filter(PasswordResetToken.user_id == user.id).delete()

    user.full_name = "Deleted User"
    user.email = f"deleted-{user.id}@deleted.invalid"
    user.password_hash = hash_password(secrets.token_urlsafe(32))
    user.is_active = False
    user.is_verified = False
    db.commit()