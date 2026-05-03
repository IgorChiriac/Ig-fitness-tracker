from anthropic import Anthropic
from datetime import datetime, timedelta
from typing import Optional, List, Dict, Any
from app.config import settings
from app.services.firebase_service import firebase_service

class ClaudeService:
    def __init__(self):
        self.client = Anthropic(api_key=settings.CLAUDE_API_KEY)
        self.model = settings.CLAUDE_MODEL

    def build_health_context(self, user_id: str, days: int = 30) -> str:
        """Build health context from user's fitness data"""
        try:
            # Get latest fitness metrics
            metrics = firebase_service.get_latest_metrics(user_id, days=days)

            if not metrics:
                return "No fitness data available yet."

            # Calculate summaries
            total_workouts = sum(len(m.get("workouts", [])) for m in metrics)
            total_calories = sum(sum(w.get("calories", 0) for w in m.get("workouts", [])) for m in metrics)
            avg_sleep = sum(m.get("sleep", {}).get("duration_hours", 0) for m in metrics) / len(metrics) if metrics else 0
            avg_sleep = round(avg_sleep, 1)

            # Fatigue and stress trends
            fatigue_scores = [m.get("fatigue_score") for m in metrics if m.get("fatigue_score")]
            stress_levels = [m.get("stress_level") for m in metrics if m.get("stress_level")]

            avg_fatigue = sum(fatigue_scores) / len(fatigue_scores) if fatigue_scores else 0
            avg_stress = sum(stress_levels) / len(stress_levels) if stress_levels else 0

            # Get recent documents
            documents = firebase_service.get_user_documents(user_id)
            doc_summary = ""
            if documents:
                doc_names = ", ".join([d.get("file_name") for d in documents[:3]])
                doc_summary = f"\nRecent medical documents: {doc_names}"

            # Build context string
            context = f"""
HEALTH DATA CONTEXT (Last {days} days):
- Total Workouts: {total_workouts}
- Total Calories Burned: {total_calories:.0f}
- Average Sleep Duration: {avg_sleep} hours
- Average Fatigue Score: {avg_fatigue:.1f}/10
- Average Stress Level: {avg_stress:.1f}/100

Recent Trends:
- Fatigue trend: {self._get_trend(fatigue_scores)}
- Sleep quality trend: {self._get_sleep_quality_trend(metrics)}
{doc_summary}

Please consider this health context when providing insights and recommendations.
"""
            return context.strip()

        except Exception as e:
            print(f"Error building health context: {e}")
            return "Unable to build health context at this time."

    def chat(self, user_id: str, message: str, include_context: bool = True) -> tuple[str, str]:
        """Send a message to Claude and get response with health context"""
        try:
            # Build system prompt
            system_prompt = "You are a helpful health and fitness advisor. You have access to the user's fitness data and can provide personalized insights about their health, sleep, fatigue, and workout patterns."

            # Build health context
            health_context = ""
            if include_context:
                health_context = self.build_health_context(user_id, days=30)
                system_prompt += f"\n\n{health_context}"

            # Call Claude API
            response = self.client.messages.create(
                model=self.model,
                max_tokens=1024,
                system=system_prompt,
                messages=[
                    {
                        "role": "user",
                        "content": message
                    }
                ]
            )

            assistant_message = response.content[0].text
            return assistant_message, health_context

        except Exception as e:
            print(f"Error in Claude chat: {e}")
            return f"Error: {str(e)}", ""

    def _get_trend(self, scores: List[float]) -> str:
        """Analyze trend in scores"""
        if not scores or len(scores) < 2:
            return "Insufficient data"

        first_half_avg = sum(scores[:len(scores)//2]) / (len(scores)//2)
        second_half_avg = sum(scores[len(scores)//2:]) / (len(scores) - len(scores)//2)

        change = second_half_avg - first_half_avg
        if change > 0.5:
            return f"Increasing (avg: {second_half_avg:.1f})"
        elif change < -0.5:
            return f"Decreasing (avg: {second_half_avg:.1f})"
        else:
            return f"Stable (avg: {second_half_avg:.1f})"

    def _get_sleep_quality_trend(self, metrics: List[Dict[str, Any]]) -> str:
        """Analyze sleep quality trend"""
        quality_scores = [m.get("sleep", {}).get("quality_score") for m in metrics if m.get("sleep")]

        if not quality_scores:
            return "No sleep data"

        avg_quality = sum(quality_scores) / len(quality_scores)
        if avg_quality > 80:
            return f"Good ({avg_quality:.0f}/100)"
        elif avg_quality > 60:
            return f"Fair ({avg_quality:.0f}/100)"
        else:
            return f"Poor ({avg_quality:.0f}/100)"

claude_service = ClaudeService()
