
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database import get_db
from models.tracking import ProgressTracking
from schemas.tracking_schema import TrackingCreate

router = APIRouter()


# ==========================
# Add Tracking API
# ==========================
@router.post("/tracking")
def add_tracking(data: TrackingCreate, db: Session = Depends(get_db)):

    new_tracking = ProgressTracking(
        user_id=data.user_id,
        weight=data.weight,
        calories=data.calories,
        record_date=data.record_date
    )

    db.add(new_tracking)
    db.commit()
    db.refresh(new_tracking)

    return {
        "message": "Tracking data added successfully",
        "tracking_id": new_tracking.id
    }


# ==========================
# Get Tracking History API
# ==========================
@router.get("/tracking/{user_id}")
def get_tracking(user_id: int, db: Session = Depends(get_db)):

    records = (
        db.query(ProgressTracking)
        .filter(ProgressTracking.user_id == user_id)
        .order_by(ProgressTracking.record_date.asc())
        .all()
    )

    return records


# ==========================
# Dashboard API
# ==========================
@router.get("/dashboard/{user_id}")
def dashboard(user_id: int, db: Session = Depends(get_db)):

    latest_record = (
        db.query(ProgressTracking)
        .filter(ProgressTracking.user_id == user_id)
        .order_by(ProgressTracking.record_date.desc())
        .first()
    )

    if latest_record is None:
        return {"message": "No tracking data found"}

    total_records = (
        db.query(ProgressTracking)
        .filter(ProgressTracking.user_id == user_id)
        .count()
    )

    return {
        "current_weight": latest_record.weight,
        "latest_calories": latest_record.calories,
        "total_records": total_records
    }


# ==========================
# Weight History API
# ==========================
@router.get("/weight-history/{user_id}")
def weight_history(user_id: int, db: Session = Depends(get_db)):

    records = (
        db.query(ProgressTracking)
        .filter(ProgressTracking.user_id == user_id)
        .order_by(ProgressTracking.record_date.asc())
        .all()
    )

    return [
        {
            "record_date": record.record_date,
            "weight": record.weight
        }
        for record in records
    ]


# ==========================
# Calories History API
# ==========================
@router.get("/calories-history/{user_id}")
def calories_history(user_id: int, db: Session = Depends(get_db)):

    records = (
        db.query(ProgressTracking)
        .filter(ProgressTracking.user_id == user_id)
        .order_by(ProgressTracking.record_date.asc())
        .all()
    )

    return [
        {
            "record_date": record.record_date,
            "calories": record.calories
        }
        for record in records
    ]


# ==========================
# Combined Sustainability Score API
# ==========================
@router.get("/sustainability-score/{user_id}")
def sustainability_score(user_id: int, db: Session = Depends(get_db)):

    records = (
        db.query(ProgressTracking)
        .filter(ProgressTracking.user_id == user_id)
        .order_by(ProgressTracking.record_date.asc())
        .all()
    )

    if not records:
        return {
            "user_id": user_id,
            "message": "No tracking data found",
            "sustainability_score": 0,
            "average_calories": 0,
            "weight_score": 0,
            "calorie_score": 0
        }

    # --------------------------
    # 1. Weight History Analysis
    # --------------------------
    first_weight = records[0].weight
    latest_weight = records[-1].weight

    if first_weight <= 0 or latest_weight <= 0:
        raise HTTPException(
            status_code=400,
            detail="Invalid weight history"
        )

    weight_change = round(latest_weight - first_weight, 2)

    # Weight stability component.
    # This rewards relatively stable weight, not necessarily
    # movement towards a user's individual goal.
    percentage_change = abs(weight_change / first_weight) * 100

    if percentage_change <= 2:
        weight_score = 100
    elif percentage_change <= 5:
        weight_score = 80
    elif percentage_change <= 10:
        weight_score = 60
    else:
        weight_score = 40

    # --------------------------
    # 2. Calories History Analysis
    # --------------------------
    calories_values = [record.calories for record in records]

    if any(value < 0 for value in calories_values):
        raise HTTPException(
            status_code=400,
            detail="Invalid calories history"
        )

    avg_calories = sum(calories_values) / len(calories_values)

    calorie_target = 2000

    calorie_difference = abs(avg_calories - calorie_target)

    if calorie_difference <= 100:
        calorie_score = 100
    elif calorie_difference <= 200:
        calorie_score = 80
    elif calorie_difference <= 400:
        calorie_score = 60
    else:
        calorie_score = 40

    # --------------------------
    # 3. Combined Score
    # --------------------------
    final_score = round(
        (weight_score * 0.5) +
        (calorie_score * 0.5)
    )

    # --------------------------
    # 4. Status
    # --------------------------
    if final_score >= 90:
        status = "Excellent"
    elif final_score >= 75:
        status = "Very Good"
    elif final_score >= 60:
        status = "Good"
    elif final_score >= 40:
        status = "Average"
    else:
        status = "Needs Improvement"

    return {
        "user_id": user_id,
        "sustainability_score": final_score,
        "average_calories": round(avg_calories, 2),
        "first_weight": first_weight,
        "latest_weight": latest_weight,
        "weight_change": weight_change,
        "weight_score": weight_score,
        "calorie_score": calorie_score,
        "status": status,
        "total_records": len(records)
    }
