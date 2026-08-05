"""Common model utilities."""
from pydantic import BaseModel


class FrozenModel(BaseModel):
    """Base model with frozen config."""
    model_config = {"frozen": True, "extra": "forbid"}
