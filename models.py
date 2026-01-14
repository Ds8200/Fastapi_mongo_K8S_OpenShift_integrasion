"""
מודלי Pydantic לוולידציה של נתוני המחבלים
"""
from pydantic import BaseModel, Field, field_validator


class ThreatModel(BaseModel):
    """
    מודל לייצוג מחבל בודד
    """
    name: str = Field(..., description="שם המחבל")
    location: str = Field(..., description="מיקום המחבל")
    danger_rate: int = Field(..., description="רמת מסוכנות (1-10)", ge=1, le=10)

    @field_validator('danger_rate')
    @classmethod
    def validate_danger_rate(cls, v):
        """
        ולידציה שרמת המסוכנות היא בין 1 ל-10
        """
        if not isinstance(v, int) or v < 1 or v > 10:
            raise ValueError('danger_rate חייב להיות מספר שלם בין 1 ל-10')
        return v


class TopThreatsResponse(BaseModel):
    """
    מודל לתגובת API - רשימת 5 המחבלים המסוכנים ביותר
    """
    count: int = Field(..., description="מספר המחבלים שהוחזרו")
    top: list[ThreatModel] = Field(..., description="רשימת המחבלים המסוכנים ביותר")
