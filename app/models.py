# app/models.py
from sqlalchemy import Column, Integer, String, Float, ForeignKey, JSON
from sqlalchemy.orm import relationship
from .database import Base

class Business(Base):
    __tablename__ = "businesses"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    category = Column(String)
    location = Column(String)
    # Aggregated Vibe Score (dynamic average)
    vibe_score = Column(Float, default=0.0)

    reviews = relationship("Review", back_populates="business")

class Review(Base):
    __tablename__ = "reviews"

    id = Column(Integer, primary_key=True, index=True)
    content = Column(String)
    
    # AI Sentiment Data
    sentiment_label = Column(String) # "POSITIVE" / "NEGATIVE"
    score = Column(Integer)          # The calculated Vibe Score (0-100)
    keywords = Column(JSON)          # Stored as JSON array
    
    business_id = Column(Integer, ForeignKey("businesses.id"))
    business = relationship("Business", back_populates="reviews")