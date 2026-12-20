from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import or_
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.deps import CurrentUser, Roles, require_role
from app.database.session import get_db
from app.models import Category, Role, User
from app.schemas.admin import (
    AdminUserResponse,
    CategoryCreate,
    CategoryResponse,
    CategoryType,
    CategoryUpdate,
    ChangeRoleRequest,
    ChangeStatusRequest,
    RoleName,
    UserListResponse,
)
from app.services.category_service import is_category_in_use

router = APIRouter(prefix="/admin", tags=["admin"])

DELETED_EMAIL_SUFFIX = "@deleted.invalid"


def get_user_or_404(db: Session, user_id: int) -> User:
    user = db.get(User, user_id)
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    return user


def ensure_not_deleted(user: User) -> None:
    if user.email.endswith(DELETED_EMAIL_SUFFIX):
        raise HTTPException(status_code=400, detail="This account was deleted by its owner")


# ---------------------------------------------------------------- users

@router.get("/users", response_model=UserListResponse)
def list_users(
    search: str | None = Query(default=None, description="Name or email"),
    role: RoleName | None = None,
    is_active: bool | None = None,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    _: CurrentUser = Depends(require_role(Roles.ADMIN)),
    db: Session = Depends(get_db),
):
    query = db.query(User).join(Role, User.role_id == Role.id)

    if search:
        like = f"%{search.strip()}%"
        query = query.filter(or_(User.full_name.ilike(like), User.email.ilike(like)))
    if role:
        query = query.filter(Role.name == role)
    if is_active is not None:
        query = query.filter(User.is_active == is_active)

    total = query.count()
    users = query.order_by(User.id.desc()).offset((page - 1) * page_size).limit(page_size).all()
    return UserListResponse(
        items=[AdminUserResponse.from_user(u) for u in users],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.get("/users/{user_id}", response_model=AdminUserResponse)
def get_user(
    user_id: int,
    _: CurrentUser = Depends(require_role(Roles.ADMIN)),
    db: Session = Depends(get_db),
):
    return AdminUserResponse.from_user(get_user_or_404(db, user_id))


@router.put("/users/{user_id}/role", response_model=AdminUserResponse)
def change_role(
    user_id: int,
    data: ChangeRoleRequest,
    admin: CurrentUser = Depends(require_role(Roles.ADMIN)),
    db: Session = Depends(get_db),
):
    # An admin cannot edit their own role, so there is always at least one admin left
    if user_id == admin.id:
        raise HTTPException(status_code=400, detail="You cannot change your own role")

    user = get_user_or_404(db, user_id)
    ensure_not_deleted(user)

    role = db.query(Role).filter(Role.name == data.role).first()
    if role is None:
        raise HTTPException(status_code=500, detail="Roles are not set up. Run: python -m app.database.seed")

    user.role_id = role.id
    db.commit()
    db.refresh(user)
    return AdminUserResponse.from_user(user)


@router.put("/users/{user_id}/status", response_model=AdminUserResponse)
def change_status(
    user_id: int,
    data: ChangeStatusRequest,
    admin: CurrentUser = Depends(require_role(Roles.ADMIN)),
    db: Session = Depends(get_db),
):
    if user_id == admin.id:
        raise HTTPException(status_code=400, detail="You cannot deactivate your own account")

    user = get_user_or_404(db, user_id)
    ensure_not_deleted(user)

    user.is_active = data.is_active
    db.commit()
    db.refresh(user)
    return AdminUserResponse.from_user(user)


# ----------------------------------------------------------- categories

@router.get("/categories", response_model=list[CategoryResponse])
def list_all_categories(
    type: CategoryType | None = None,
    _: CurrentUser = Depends(require_role(Roles.ADMIN)),
    db: Session = Depends(get_db),
):
    query = db.query(Category)
    if type:
        query = query.filter(Category.type == type)
    return query.order_by(Category.type, Category.name).all()


@router.post("/categories", response_model=CategoryResponse, status_code=201)
def create_category(
    data: CategoryCreate,
    _: CurrentUser = Depends(require_role(Roles.ADMIN)),
    db: Session = Depends(get_db),
):
    category = Category(name=data.name, type=data.type)
    db.add(category)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="This category already exists for that type")
    db.refresh(category)
    return category


@router.put("/categories/{category_id}", response_model=CategoryResponse)
def update_category(
    category_id: int,
    data: CategoryUpdate,
    _: CurrentUser = Depends(require_role(Roles.ADMIN)),
    db: Session = Depends(get_db),
):
    category = db.get(Category, category_id)
    if category is None:
        raise HTTPException(status_code=404, detail="Category not found")

    if data.name is not None:
        category.name = data.name
    if data.is_active is not None:
        category.is_active = data.is_active

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="This category already exists for that type")
    db.refresh(category)
    return category


@router.delete("/categories/{category_id}")
def delete_category(
    category_id: int,
    _: CurrentUser = Depends(require_role(Roles.ADMIN)),
    db: Session = Depends(get_db),
):
    category = db.get(Category, category_id)
    if category is None:
        raise HTTPException(status_code=404, detail="Category not found")

    if is_category_in_use(db, category_id):
        raise HTTPException(
            status_code=409,
            detail="This category is in use. Deactivate it instead of deleting it.",
        )

    db.delete(category)
    db.commit()
    return {"message": "Category deleted"}