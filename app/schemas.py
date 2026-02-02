# app/schemas.py
from pydantic import BaseModel
from typing import List, Optional

# --- Review Schemas ---
class ReviewCreate(BaseModel):
    business_id: int
    content: str

class ReviewResponse(BaseModel):
    id: int
    content: str
    sentiment_label: str
    score: int
    keywords: List[str]
    
    class Config:
        from_attributes = True

# --- Business Schemas ---
class BusinessCreate(BaseModel):
    name: str
    category: str
    location: str

class BusinessResponse(BaseModel):
    id: int
    name: str
    category: str
    location: str
    vibe_score: float
    reviews: List[ReviewResponse] = []

    class Config:
        from_attributes = True