"""
Comprehensive QA API, NLP/GRU, and State Machine tests for Awaaz Saathi backend.
"""

import sys
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BACKEND_DIR))

from fastapi.testclient import TestClient
from app.main import app
from app.services.intent_classifier import classifier_service
from app.services.nlp_preprocessor import preprocess_utterance

client = TestClient(app)


def test_health_and_root_endpoints():
    r_root = client.get("/")
    assert r_root.status_code == 200
    assert r_root.json()["name"] == "Awaaz Saathi"

    res = client.get("/api/health")
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "ok"
    assert data["gru_model_loaded"] is True
    assert data["inference_mode"] == "gru_model"


def test_api_validation_and_error_responses():
    # Empty text rejected by Pydantic (422)
    r_empty = client.post("/api/intent/predict", json={"text": "", "language": "pa"})
    assert r_empty.status_code == 422

    # Non-existent bill returns 404
    r_bill = client.get("/api/electricity/bill/0000000000")
    assert r_bill.status_code == 404

    # Past date on direct appointment endpoint returns 400
    r_appt = client.post(
        "/api/appointments",
        json={
            "clinic_name": "City Care Clinic",
            "date": "01 January 2020",
            "time": "10:00 AM",
            "patient_name": "Harpreet Singh",
            "language": "pa",
        },
    )
    assert r_appt.status_code == 400


def test_nlp_preprocessing_example():
    tokens, normalized, lang = preprocess_utterance("Mujhe apna bijli da bill check karna hai.")
    assert "electricity" in tokens
    assert "bill" in tokens
    assert "check" in tokens
    assert "electricity" in normalized and "bill" in normalized


def test_gru_intent_predictions():
    cases = [
        ("Mera bijli da bill check karo.", "electricity_bill"),
        ("Mujhe government scheme ke baare mein batao.", "government_scheme"),
        ("Clinic appointment book karni hai.", "clinic_appointment"),
        ("Dubara sunao", "repeat_response"),
        ("Language change karo", "change_language"),
        ("Sat Sri Akal", "greeting"),
    ]
    for text, expected in cases:
        res = client.post("/api/intent/predict", json={"text": text, "language": "pa"})
        assert res.status_code == 200
        body = res.json()
        assert body["intent"] == expected, f"Expected {expected} for '{text}', got {body}"
        assert body["inference_source"] == "gru_model"
        assert body["model_status"] == "gru_active"
        assert body["confidence"] >= 0.55


def test_ambiguous_or_unknown_request_handled_safely():
    res = client.post("/api/intent/predict", json={"text": "Aaj mausam kaisa hai", "language": "pa"})
    assert res.status_code == 200
    body = res.json()
    assert body["needs_clarification"] is True
    assert body["model_status"] == "gru_active"


def test_deterministic_fallback_when_forced():
    intent, conf, _, _, source, _, _ = classifier_service.predict(
        "Mujhe apna bijli da bill check karna hai", force_fallback=True
    )
    assert intent == "electricity_bill"
    assert source == "deterministic_fallback"
    assert conf > 0.5


def test_electricity_bill_full_flow_with_correction_and_not_found():
    sid = "test-elec-qa"
    r1 = client.post("/api/conversation/message", json={"session_id": sid, "text": "Mera bijli da bill check karo", "language": "pa"})
    assert r1.status_code == 200
    assert r1.json()["step"] == "ask_account"

    # Invalid account number
    r2 = client.post("/api/conversation/message", json={"session_id": sid, "text": "12345", "language": "pa"})
    assert r2.json()["step"] == "ask_account"

    # Valid format but not in demo JSON -> confirm -> not found -> re-ask
    r3 = client.post("/api/conversation/message", json={"session_id": sid, "text": "0000000000", "language": "pa"})
    assert r3.json()["step"] == "confirm_account"
    r3_confirm = client.post("/api/conversation/message", json={"session_id": sid, "text": "yes", "language": "pa"})
    assert r3_confirm.json()["step"] == "ask_account"

    # Provide 9876543210, reject via "change", then provide 1234567890 and confirm
    r4 = client.post("/api/conversation/message", json={"session_id": sid, "text": "9876543210", "language": "pa"})
    assert r4.json()["step"] == "confirm_account"
    r5 = client.post("/api/conversation/message", json={"session_id": sid, "text": "change", "language": "pa"})
    assert r5.json()["step"] == "ask_account"

    r6 = client.post("/api/conversation/message", json={"session_id": sid, "text": "1234567890", "language": "pa"})
    assert r6.json()["step"] == "confirm_account"
    r7 = client.post("/api/conversation/message", json={"session_id": sid, "text": "Haan", "language": "pa"})
    body = r7.json()
    assert body["step"] == "completed"
    assert "850" in body["reply_text"]
    assert body["structured_data"]["bill"]["account_number"] == "1234567890"


def test_government_scheme_profiles_and_no_match():
    # Direct matching API tests across profiles
    r_farmer = client.post("/api/schemes/match", json={"role": "farmer", "state": "Punjab", "annual_income": 150000})
    assert r_farmer.status_code == 200
    assert r_farmer.json()["matched_count"] >= 1
    assert "Prototype guidance" in r_farmer.json()["disclaimer"]

    r_student = client.post("/api/schemes/match", json={"role": "student", "state": "Punjab", "annual_income": 120000})
    assert r_student.status_code == 200
    assert r_student.json()["matched_count"] >= 1

    # Very high income -> no matching schemes
    r_none = client.post("/api/schemes/match", json={"role": "other", "state": "Punjab", "annual_income": 5000000})
    assert r_none.status_code == 200
    assert r_none.json()["matched_count"] == 0

    # Conversational flow
    sid = "test-scheme-qa"
    r1 = client.post("/api/conversation/message", json={"session_id": sid, "text": "Mere layi kehri government scheme hai", "language": "pa"})
    assert r1.json()["step"] == "ask_role"
    r2 = client.post("/api/conversation/message", json={"session_id": sid, "text": "shopkeeper", "language": "pa"})
    assert r2.json()["step"] == "ask_state"
    r3 = client.post("/api/conversation/message", json={"session_id": sid, "text": "Punjab", "language": "pa"})
    assert r3.json()["step"] == "ask_income"
    r4 = client.post("/api/conversation/message", json={"session_id": sid, "text": "unclear", "language": "pa"})
    assert r4.json()["step"] == "ask_assistance"
    r5 = client.post("/api/conversation/message", json={"session_id": sid, "text": "all", "language": "pa"})
    assert r5.json()["step"] == "completed"
    assert len(r5.json()["structured_data"]["schemes"]) >= 1


def test_clinic_appointment_validation_correction_and_cancel():
    sid = "test-clinic-qa"
    r1 = client.post("/api/conversation/message", json={"session_id": sid, "text": "Clinic appointment book karni hai", "language": "pa"})
    assert r1.json()["step"] == "ask_clinic"

    # Invalid/numeric clinic name rejected
    r_bad_clinic = client.post("/api/conversation/message", json={"session_id": sid, "text": "1", "language": "pa"})
    assert r_bad_clinic.json()["step"] == "ask_clinic"

    r2 = client.post("/api/conversation/message", json={"session_id": sid, "text": "City Care Clinic", "language": "pa"})
    assert r2.json()["step"] == "ask_date"

    # Past date rejected
    r_bad_date = client.post("/api/conversation/message", json={"session_id": sid, "text": "01 January 2020", "language": "pa"})
    assert r_bad_date.json()["step"] == "ask_date"

    r3 = client.post("/api/conversation/message", json={"session_id": sid, "text": "tomorrow", "language": "pa"})
    assert r3.json()["step"] == "ask_time"

    # Invalid time rejected
    r_bad_time = client.post("/api/conversation/message", json={"session_id": sid, "text": "invalid time", "language": "pa"})
    assert r_bad_time.json()["step"] == "ask_time"

    # Natural Punjabi time accepted
    r4 = client.post("/api/conversation/message", json={"session_id": sid, "text": "10 vajje", "language": "pa"})
    assert r4.json()["step"] == "ask_patient"

    r5 = client.post("/api/conversation/message", json={"session_id": sid, "text": "Harpreet Singh", "language": "pa"})
    assert r5.json()["step"] == "confirm_appointment"
    assert "10:00 AM" in r5.json()["reply_text"]

    # Change time from summary -> returns to summary
    r_chg_time = client.post("/api/conversation/message", json={"session_id": sid, "text": "change time", "language": "pa"})
    assert r_chg_time.json()["step"] == "ask_time"
    r_new_time = client.post("/api/conversation/message", json={"session_id": sid, "text": "04:00 PM", "language": "pa"})
    assert r_new_time.json()["step"] == "confirm_appointment"
    assert "04:00 PM" in r_new_time.json()["reply_text"]

    # Confirm appointment
    r6 = client.post("/api/conversation/message", json={"session_id": sid, "text": "yes", "language": "pa"})
    body = r6.json()
    assert body["step"] == "completed"
    assert body["structured_data"]["appointment"]["reference_number"].startswith("DEMO-")

    # Cancellation flow test
    sid_cancel = "test-clinic-cancel"
    client.post("/api/conversation/message", json={"session_id": sid_cancel, "text": "Clinic appointment book karni hai", "language": "en"})
    client.post("/api/conversation/message", json={"session_id": sid_cancel, "text": "City Care Clinic", "language": "en"})
    client.post("/api/conversation/message", json={"session_id": sid_cancel, "text": "tomorrow", "language": "en"})
    client.post("/api/conversation/message", json={"session_id": sid_cancel, "text": "10:00 AM", "language": "en"})
    client.post("/api/conversation/message", json={"session_id": sid_cancel, "text": "Gurpreet Kaur", "language": "en"})
    r_cancel = client.post("/api/conversation/message", json={"session_id": sid_cancel, "text": "cancel", "language": "en"})
    assert r_cancel.json()["active_service"] is None
    assert "cancelled" in r_cancel.json()["reply_text"].lower()
