"""
FastAPI REST API routes for Awaaz Saathi.
"""

from fastapi import APIRouter, HTTPException
from app.schemas.api_schemas import (
    ClinicAppointmentRequest,
    ConversationMessageRequest,
    ConversationMessageResponse,
    IntentPredictRequest,
    IntentPredictResponse,
    SchemeMatchRequest,
)
from app.services.conversation_manager import _parse_date_input, conversation_manager
from app.services.data_store import data_store
from app.services.intent_classifier import classifier_service

router = APIRouter(prefix="/api")


@router.get("/health")
def health_check():
    return {
        "status": "ok",
        "service": "awaaz-saathi-backend",
        "gru_model_loaded": classifier_service.model_loaded,
        "inference_mode": "gru_model" if classifier_service.model_loaded else "deterministic_fallback",
    }


@router.post("/intent/predict", response_model=IntentPredictResponse)
def predict_intent(req: IntentPredictRequest):
    intent, confidence, normalized, detected_lang, source, needs_clarification, probs = (
        classifier_service.predict(req.text)
    )
    return IntentPredictResponse(
        intent=intent,
        confidence=confidence,
        normalized_text=normalized,
        detected_language=detected_lang,
        inference_source=source,
        model_status="gru_active" if source == "gru_model" else "fallback_active",
        needs_clarification=needs_clarification,
        probabilities=probs,
    )


@router.post("/conversation/message", response_model=ConversationMessageResponse)
def conversation_message(req: ConversationMessageRequest):
    return conversation_manager.handle_message(
        session_id=req.session_id,
        text=req.text,
        language=req.language,
        action=req.action,
    )


@router.get("/electricity/bill/{account_number}")
def get_electricity_bill(account_number: str):
    bill = data_store.find_bill_by_account(account_number)
    if not bill:
        raise HTTPException(
            status_code=404,
            detail="Demo account number not found. Try 1234567890 or 9876543210.",
        )
    return {"bill": bill, "is_demo": True}


@router.get("/schemes")
def list_schemes():
    return {"schemes": data_store.schemes, "is_demo": True}


@router.post("/schemes/match")
def match_schemes(req: SchemeMatchRequest):
    matched = data_store.match_schemes(
        role=req.role,
        state=req.state,
        annual_income=req.annual_income,
        assistance_type=req.assistance_type,
    )
    return {
        "matched_count": len(matched),
        "schemes": matched,
        "disclaimer": "Prototype guidance only, not official eligibility confirmation.",
        "is_demo": True,
    }


@router.get("/clinics")
def list_clinics():
    return {"clinics": data_store.list_clinics(), "is_demo": True}


@router.get("/appointments")
def list_appointments():
    return {"appointments": data_store.appointments, "is_demo": True}


@router.post("/appointments")
def create_appointment(req: ClinicAppointmentRequest):
    parsed_date = _parse_date_input(req.date)
    if not parsed_date:
        raise HTTPException(status_code=400, detail="Invalid or past appointment date.")
    record = data_store.create_appointment(
        clinic_name=req.clinic_name,
        date_str=parsed_date,
        time_str=req.time,
        patient_name=req.patient_name,
    )
    return {"appointment": record, "is_demo": True}
