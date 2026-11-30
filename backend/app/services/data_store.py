"""
Simulated Data Store for Awaaz Saathi.
Loads JSON datasets for electricity bills, government schemes, and clinics,
and stores simulated clinic appointments in memory.
"""

import json
import uuid
from pathlib import Path
from typing import Any, Dict, List, Optional

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def _load_json(filename: str) -> List[Dict[str, Any]]:
    path = DATA_DIR / filename
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


class SimulatedDataStore:
    def __init__(self) -> None:
        self.bills: List[Dict[str, Any]] = _load_json("electricity_bills.json")
        self.schemes: List[Dict[str, Any]] = _load_json("schemes.json")
        self.clinics: List[Dict[str, Any]] = _load_json("clinics.json")
        self.appointments: List[Dict[str, Any]] = []

    def find_bill_by_account(self, account_number: str) -> Optional[Dict[str, Any]]:
        cleaned = account_number.strip()
        for bill in self.bills:
            if bill["account_number"] == cleaned:
                return bill
        return None

    def get_sample_account_numbers(self) -> List[str]:
        return [b["account_number"] for b in self.bills]

    def match_schemes(
        self,
        role: str,
        state: str,
        annual_income: int,
        assistance_type: str = "all",
    ) -> List[Dict[str, Any]]:
        role_l = role.lower().strip()
        state_l = state.lower().strip()
        assist_l = assistance_type.lower().strip()

        matched: List[Dict[str, Any]] = []
        for scheme in self.schemes:
            elig = scheme["eligibility"]
            role_match = role_l in elig["roles"] or "other" == role_l
            income_match = annual_income <= elig["max_income"]
            state_match = state_l in elig["states"] or "all" in elig["states"]
            assist_match = assist_l in ("all", "any", "") or assist_l == scheme["category"]

            if role_match and income_match and state_match and assist_match:
                matched.append(scheme)

        # If strict assistance_type filter returned nothing, relax assistance_type
        if not matched and assist_l not in ("all", "any", ""):
            for scheme in self.schemes:
                elig = scheme["eligibility"]
                if (role_l in elig["roles"] or "other" == role_l) and annual_income <= elig["max_income"]:
                    matched.append(scheme)

        return matched

    def list_clinics(self) -> List[Dict[str, Any]]:
        return self.clinics

    def create_appointment(
        self,
        clinic_name: str,
        date_str: str,
        time_str: str,
        patient_name: str,
    ) -> Dict[str, Any]:
        ref = f"DEMO-{uuid.uuid4().hex[:6].upper()}"
        record = {
            "reference_number": ref,
            "clinic_name": clinic_name,
            "date": date_str,
            "time": time_str,
            "patient_name": patient_name,
            "status": "Simulated Booking Confirmed",
            "is_demo": True,
        }
        self.appointments.insert(0, record)
        return record


data_store = SimulatedDataStore()
