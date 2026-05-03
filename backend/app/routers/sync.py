from fastapi import APIRouter, Depends, HTTPException
from datetime import datetime, timedelta
from typing import Optional
from app.models import SyncStatus, DailyMetrics, Workout, Sleep
from app.services.garmin_service import garmin_service
from app.services.firebase_service import firebase_service

router = APIRouter(prefix="/sync", tags=["sync"])

async def get_current_user(authorization: Optional[str] = None) -> str:
    """Extract user ID from auth header (simplified)"""
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Unauthorized")
    # In production, verify JWT token and extract user_id
    user_id = authorization.replace("Bearer ", "")
    return user_id

@router.post("/garmin")
async def sync_garmin_manual(days_back: int = 7, user_id: str = Depends(get_current_user)) -> SyncStatus:
    """Manually trigger Garmin sync"""
    try:
        start_date = datetime.utcnow() - timedelta(days=days_back)
        end_date = datetime.utcnow()

        # Fetch data from Garmin
        workouts = garmin_service.fetch_activities(start_date, end_date)
        sleep_data = garmin_service.fetch_sleep(start_date, end_date)
        stress_data = garmin_service.fetch_stress_levels(start_date, end_date)

        # Group by date and save
        synced_count = 0
        dates_processed = set()

        # Process workouts
        for workout in workouts:
            date = workout.start_time.strftime("%Y-%m-%d")
            dates_processed.add(date)

        # Process sleep and stress for each date
        for sleep in sleep_data:
            date = sleep.date
            dates_processed.add(date)

        # Save metrics for each date
        for date in dates_processed:
            date_workouts = [w for w in workouts if w.start_time.strftime("%Y-%m-%d") == date]
            date_sleep = next((s for s in sleep_data if s.date == date), None)
            stress_level = stress_data.get(date, None)

            metrics = DailyMetrics(
                date=date,
                workouts=date_workouts,
                sleep=date_sleep,
                stress_level=stress_level,
                fatigue_score=None
            )

            if firebase_service.save_daily_metrics(user_id, metrics):
                synced_count += 1

        # Update last sync
        firebase_service.update_last_sync(user_id)

        return SyncStatus(
            success=True,
            message=f"Successfully synced {synced_count} days of data",
            synced_records=synced_count,
            last_sync_time=datetime.utcnow()
        )

    except Exception as e:
        return SyncStatus(
            success=False,
            message=f"Sync failed: {str(e)}",
            synced_records=0
        )

@router.post("/garmin-auto")
async def sync_garmin_auto() -> SyncStatus:
    """Automated Garmin sync endpoint (called by cron job)"""
    try:
        # This endpoint is called by external cron jobs
        # For now, it's a placeholder that would typically:
        # 1. Get all users who have Garmin connected
        # 2. Sync data for each user
        # 3. Log results

        return SyncStatus(
            success=True,
            message="Auto-sync would sync all users (not implemented in demo)",
            synced_records=0,
            last_sync_time=datetime.utcnow()
        )

    except Exception as e:
        return SyncStatus(
            success=False,
            message=f"Auto-sync failed: {str(e)}",
            synced_records=0
        )
