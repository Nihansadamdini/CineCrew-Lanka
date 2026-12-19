from dataclasses import asdict

from fastapi import APIRouter, Depends

from app.core.deps import CurrentUser, Roles, get_current_user, require_role

router = APIRouter(prefix="/dev", tags=["dev: mock auth"])


@router.get("/me")
def me(user: CurrentUser = Depends(get_current_user)):
    return asdict(user)


@router.get("/director-only")
def director_only(user: CurrentUser = Depends(require_role(Roles.DIRECTOR_PRODUCER))):
    return {"message": f"Hello {user.full_name}, you are a director"}


@router.get("/admin-only")
def admin_only(user: CurrentUser = Depends(require_role(Roles.ADMIN))):
    return {"message": f"Hello {user.full_name}, you are an admin"}