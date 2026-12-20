from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.deps import CurrentUser, get_current_user
from app.database.session import get_db
from app.models import Category
from app.schemas.admin import CategoryResponse, CategoryType

router = APIRouter(tags=["categories"])


@router.get("/categories", response_model=list[CategoryResponse])
def list_categories(
    type: CategoryType | None = None,
    _: CurrentUser = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Active categories for dropdowns (profile forms, search filters). Any logged-in user."""
    query = db.query(Category).filter(Category.is_active.is_(True))
    if type:
        query = query.filter(Category.type == type)
    return query.order_by(Category.type, Category.name).all()