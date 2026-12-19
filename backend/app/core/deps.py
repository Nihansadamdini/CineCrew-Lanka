from dataclasses import dataclass

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.core.security import decode_access_token
from app.database.session import get_db
from app.models import User

bearer_scheme = HTTPBearer(auto_error=False)


class Roles:
    DIRECTOR_PRODUCER = "director_producer"
    TEAM_MEMBER = "team_member"
    TALENT = "talent"
    SERVICE_PROVIDER = "service_provider"
    LOCATION_OWNER = "location_owner"
    SPONSOR = "sponsor"
    ADMIN = "admin"


@dataclass
class CurrentUser:
    id: int
    email: str
    full_name: str
    role: str


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> CurrentUser:
    unauthorized = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Not authenticated",
        headers={"WWW-Authenticate": "Bearer"},
    )
    if credentials is None:
        raise unauthorized

    payload = decode_access_token(credentials.credentials)
    if payload is None:
        raise unauthorized

    try:
        user_id = int(payload.get("sub"))
    except (TypeError, ValueError):
        raise unauthorized

    user = db.get(User, user_id)
    if user is None or not user.is_active:
        raise unauthorized

    return CurrentUser(id=user.id, email=user.email, full_name=user.full_name, role=user.role.name)


def require_role(*allowed_roles: str):
    """Use as: user = Depends(require_role(Roles.ADMIN, Roles.DIRECTOR_PRODUCER))"""

    def checker(user: CurrentUser = Depends(get_current_user)) -> CurrentUser:
        if user.role not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You do not have permission to do this",
            )
        return user

    return checker