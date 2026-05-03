from fastapi import APIRouter, Depends, HTTPException
from datetime import datetime, timedelta
from typing import Optional, List
from app.models import HealthSummary, DailyMetrics, WeeklySummary
from app.services.firebase_service import firebase_service

router = APIRouter(prefix="/health", tags=["health"])

async def get_current_user(authorization: Optional[str] = None) -> str:
    """Extract user ID from auth header"""
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Unauthorized")
    user_id = authorization.replace("Bearer ", "")
    return user_id

@router.get("/summary")
async def get_health_summary(user_id: str = Depends(get_current_user)) -> HealthSummary:
    """Get today and weekly health summary"""
    try:
        today = datetime.utcnow().strftime("%Y-%m-%d")
        today_metrics = firebase_service.get_daily_metrics(user_id, today)

        # Get weekly data (last 7 days)
        week_start = (datetime.utcnow() - timedelta(days=7)).strftime("%Y-%m-%d")
        week_end = datetime.utcnow().strftime("%Y-%m-%d")
        weekly_metrics = firebase_service.get_metrics_range(user_id, week_start, week_end)

        # Calculate weekly summary
        weekly_summary = None
        if weekly_metrics:
            total_workouts = sum(len(m.get("workouts", [])) for m in weekly_metrics)
            total_calories = sum(
                sum(w.get("calories", 0) for w in m.get("workouts", []))
                for m in weekly_metrics
            )
            avg_sleep = sum(m.get("sleep", {}).get("duration_hours", 0) for m in weekly_metrics) / len(weekly_metrics)

            fatigue_scores = [m.get("fatigue_score") for m in weekly_metrics if m.get("fatigue_score")]
            avg_fatigue = sum(fatigue_scores) / len(fatigue_scores) if fatigue_scores else 0

            stress_levels = [m.get("stress_level") for m in weekly_metrics if m.get("stress_level")]
            avg_stress = sum(stress_levels) / len(stress_levels) if stress_levels else 0

            weekly_summary = WeeklySummary(
                week_start=week_start,
                week_end=week_end,
                total_workouts=total_workouts,
                total_calories=total_calories,
                avg_sleep_hours=round(avg_sleep, 1),
                avg_fatigue_score=round(avg_fatigue, 1),
                avg_stress_level=round(avg_stress, 1)
            )

        return HealthSummary(
            today=today_metrics,
            weekly=weekly_summary
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/workouts")
async def get_workouts(days: int = 30, user_id: str = Depends(get_current_user)):
    """Get workout history"""
    try:
        start_date = (datetime.utcnow() - timedelta(days=days)).strftime("%Y-%m-%d")
        end_date = datetime.utcnow().strftime("%Y-%m-%d")

        metrics = firebase_service.get_metrics_range(user_id, start_date, end_date)

        all_workouts = []
        for m in metrics:
            for workout in m.get("workouts", []):
                workout["date"] = m.get("date")
                all_workouts.append(workout)

        return {"workouts": all_workouts, "total": len(all_workouts)}

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/sleep")
async def get_sleep_data(days: int = 30, user_id: str = Depends(get_current_user)):
    """Get sleep data history"""
    try:
        start_date = (datetime.utcnow() - timedelta(days=days)).strftime("%Y-%m-%d")
        end_date = datetime.utcnow().strftime("%Y-%m-%d")

        metrics = firebase_service.get_metrics_range(user_id, start_date, end_date)

        sleep_records = []
        for m in metrics:
            if m.get("sleep"):
                sleep = m.get("sleep")
                sleep["date"] = m.get("date")
                sleep_records.append(sleep)

        avg_duration = sum(s.get("duration_hours", 0) for s in sleep_records) / len(sleep_records) if sleep_records else 0
        avg_quality = sum(s.get("quality_score", 0) for s in sleep_records) / len(sleep_records) if sleep_records else 0

        return {
            "sleep_records": sleep_records,
            "avg_duration_hours": round(avg_duration, 1),
            "avg_quality_score": round(avg_quality, 0),
            "total_records": len(sleep_records)
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/fatigue")
async def get_fatigue_metrics(days: int = 30, user_id: str = Depends(get_current_user)):
    """Get fatigue and stress metrics"""
    try:
        start_date = (datetime.utcnow() - timedelta(days=days)).strftime("%Y-%m-%d")
        end_date = datetime.utcnow().strftime("%Y-%m-%d")

        metrics = firebase_service.get_metrics_range(user_id, start_date, end_date)

        fatigue_data = []
        for m in metrics:
            fatigue_data.append({
                "date": m.get("date"),
                "fatigue_score": m.get("fatigue_score"),
                "stress_level": m.get("stress_level")
            })

        fatigue_scores = [d.get("fatigue_score") for d in fatigue_data if d.get("fatigue_score")]
        stress_levels = [d.get("stress_level") for d in fatigue_data if d.get("stress_level")]

        avg_fatigue = sum(fatigue_scores) / len(fatigue_scores) if fatigue_scores else 0
        avg_stress = sum(stress_levels) / len(stress_levels) if stress_levels else 0

        return {
            "metrics": fatigue_data,
            "avg_fatigue": round(avg_fatigue, 1),
            "avg_stress": round(avg_stress, 1),
            "total_records": len(fatigue_data)
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
