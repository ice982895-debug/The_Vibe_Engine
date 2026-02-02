# app/main.py
from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session 
from typing import List

from . import models, schemas, database
from .ml.engine import vibe_engine


# Initialize Database
models.Base.metadata.create_all(bind=database.engine)

app = FastAPI(title="VibeCheck Business API", description="Real-time sentiment-driven reputation")

origins = [
    "http://localhost:5173", # Default Vite React port
    "http://localhost:3000", # Default Create React App port
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Helper Function: Update Average Score ---
def update_business_vibe(db: Session, business_id: int):
    """
    Recalculates the average Vibe Score for a business based on all its reviews.
    """
    reviews = db.query(models.Review).filter(models.Review.business_id == business_id).all()
    if not reviews:
        return
    
    total_score = sum(r.score for r in reviews)
    new_average = total_score / len(reviews)
    
    business = db.query(models.Business).filter(models.Business.id == business_id).first()
    business.vibe_score = new_average
    db.commit()
    db.refresh(business)

# --- Endpoints ---

@app.post("/businesses/", response_model=schemas.BusinessResponse)
def create_business(business: schemas.BusinessCreate, db: Session = Depends(database.get_db)):
    """Create a new business listing."""
    db_business = models.Business(
        name=business.name, 
        category=business.category, 
        location=business.location,
        vibe_score=50.0 # Default neutral vibe
    )
    db.add(db_business)
    db.commit()
    db.refresh(db_business)
    return db_business

@app.get("/businesses/", response_model=List[schemas.BusinessResponse])
def read_businesses(skip: int = 0, limit: int = 100, db: Session = Depends(database.get_db)):
    """List all businesses."""
    return db.query(models.Business).offset(skip).limit(limit).all()

@app.get("/businesses/{business_id}", response_model=schemas.BusinessResponse)
def read_business(business_id: int, db: Session = Depends(database.get_db)):
    """Get specific business details (for the Vibe Meter)."""
    business = db.query(models.Business).filter(models.Business.id == business_id).first()
    if business is None:
        raise HTTPException(status_code=404, detail="Business not found")
    return business

@app.post("/reviews/", response_model=schemas.ReviewResponse)
def create_review(review: schemas.ReviewCreate, db: Session = Depends(database.get_db)):
    """
    1. Receives Review Content.
    2. Sends text to DS Service (Vibe Engine).
    3. Gets Score & Keywords.
    4. Saves to DB.
    5. Updates Business Overall Score.
    """
    # Check if business exists
    business = db.query(models.Business).filter(models.Business.id == review.business_id).first()
    if not business:
        raise HTTPException(status_code=404, detail="Business not found")

    # --- STEP 2 & 3: DS Service Analysis ---
    analysis_result = vibe_engine.analyze(review.content)
    
    # --- STEP 4: Save to DB ---
    db_review = models.Review(
        business_id=review.business_id,
        content=review.content,
        sentiment_label=analysis_result['sentiment'],
        score=analysis_result['vibe_score'],
        keywords=analysis_result['keywords']
    )
    db.add(db_review)
    db.commit()
    db.refresh(db_review)

    # --- STEP 5: Re-calculate Business Average ---
    update_business_vibe(db, review.business_id)

    return db_review