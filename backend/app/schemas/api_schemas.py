"""
Pydantic schemas for Awaaz Saathi FastAPI endpoints.
"""

from typing import Any, Dict, List, Literal, Optional
from pydantic import BaseModel, Field

LanguageCode = Literal["pa", "hi", "en"]


class IntentPredictRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=500)
    language: Optional[LanguageCode] = "pa"


class IntentPredictResponse(BaseModel):
    intent: str
    confidence: float
    normalized_text: str
    detected_language: str
    inference_source: Literal["gru_model", "deterministic_fallback"]
    model_status: Literal["gru_active", "fallback_active"]
    needs_clarification: bool
    probabilities: Dict[str, float]


class ConversationMessageRequest(BaseModel):
    session_id: str = Field(..., min_length=1, max_length=100)
    text: str = Field(..., min_length=1, max_length=500)
    language: LanguageCode = "pa"
    action: Optional[str] = None


class ActionButton(BaseModel):
    label: str
    value: str
    action: str
    variant: Literal["primary", "secondary", "danger", "ghost"] = "secondary"


class ConversationMessageResponse(BaseModel):
    session_id: str
    reply_text: str
    language: LanguageCode
    intent: str
    confidence: float
    inference_source: Literal["gru_model", "deterministic_fallback"]
    active_service: Optional[str] = None
    step: Optional[str] = None
    quick_actions: List[ActionButton] = []
    structured_data: Optional[Dict[str, Any]] = None
    is_demo: bool = True


class SchemeMatchRequest(BaseModel):
    role: Literal["farmer", "student", "shopkeeper", "other"]
    state: str = "Punjab"
    annual_income: int = Field(..., ge=0)
    assistance_type: str = "all"
    language: LanguageCode = "pa"


class ClinicAppointmentRequest(BaseModel):
    clinic_name: str = Field(..., min_length=2, max_length=120)
    date: str = Field(..., min_length=4, max_length=40)
    time: str = Field(..., min_length=2, max_length=30)
    patient_name: str = Field(..., min_length=2, max_length=100)
    language: LanguageCode = "pa"
