import importlib
import pkgutil

from app.models.category import Category
from app.models.consent import Consent
from app.models.password_reset_token import PasswordResetToken
from app.models.privacy_setting import PrivacySetting
from app.models.role import Role
from app.models.user import User

# Load every other model file in this folder (talent, production, booking, photos...)
# so all relationship("ClassName") references can be resolved, whoever wrote the model.
for _module in pkgutil.iter_modules(__path__):
    importlib.import_module(f"{__name__}.{_module.name}")

__all__ = ["Category", "Consent", "PasswordResetToken", "PrivacySetting", "Role", "User"]