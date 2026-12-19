from pydantic import BaseModel
from ..core.input_rules import InputRules
class PasswordChangeIn(InputRules, BaseModel):
    old_password: str
    new_password: str
