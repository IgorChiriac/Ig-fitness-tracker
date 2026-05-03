from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime

# ===== User Models =====
class UserProfile(BaseModel):
    user_id: str
    email: str
    display_name: Optional[str] = None
    garmin_connected: bool = False
    created_at: datetime = Field(default_factory=datetime.utcnow)
    last_sync: Optional[datetime] = None

# ===== Fitness Data Models =====
class Workout(BaseModel):
    activity_type: str
    duration_minutes: int
    calories: float
    distance_km: Optional[float] = None
    heart_rate_avg: Optional[int] = None
    heart_rate_max: Optional[int] = None
    start_time: datetime
    end_time: datetime

class Sleep(BaseModel):
    date: str
    duration_hours: float
    quality_score: int  # 0-100
    deep_sleep_minutes: Optional[int] = None
    light_sleep_minutes: Optional[int] = None
    rem_sleep_minutes: Optional[int] = None

class DailyMetrics(BaseModel):
    date: str
    workouts: List[Workout] = []
    sleep: Optional[Sleep] = None
    stress_level: Optional[int] = None  # 0-100
    fatigue_score: Optional[int] = None  # 0-10
    steps: Optional[int] = None
    calories_burned: Optional[float] = None

# ===== Chat & Document Models =====
class ChatMessage(BaseModel):
    role: str  # "user" or "assistant"
    content: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)

class ChatSession(BaseModel):
    session_id: str
    user_id: str
    messages: List[ChatMessage] = []
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

class ChatRequest(BaseModel):
    message: str
    include_context: bool = True

class ChatResponse(BaseModel):
    response: str
    context_used: str

class Document(BaseModel):
    document_id: str
    user_id: str
    file_name: str
    file_type: str  # pdf, image, etc
    storage_path: str
    uploaded_at: datetime = Field(default_factory=datetime.utcnow)
    description: Optional[str] = None

# ===== Garmin Sync Models =====
class GarminSyncRequest(BaseModel):
    days_back: Optional[int] = 7

class SyncStatus(BaseModel):
    success: bool
    message: str
    synced_records: int
    last_sync_time: Optional[datetime] = None

# ===== Health Summary Models =====
class WeeklySummary(BaseModel):
    week_start: str
    week_end: str
    total_workouts: int
    total_calories: float
    avg_sleep_hours: float
    avg_fatigue_score: float
    avg_stress_level: float

class HealthSummary(BaseModel):
    today: Optional[DailyMetrics] = None
    weekly: Optional[WeeklySummary] = None
    monthly_trends: Optional[dict] = None
