from collections.abc import Callable

from sqlalchemy.orm import Session

# Other modules register a check here. Each check is called as check(db, category_id)
# and returns True if that category is used (e.g. by a profile).
# A used category cannot be deleted, only deactivated.
CATEGORY_IN_USE_CHECKS: list[Callable[[Session, int], bool]] = []


def is_category_in_use(db: Session, category_id: int) -> bool:
    return any(check(db, category_id) for check in CATEGORY_IN_USE_CHECKS)