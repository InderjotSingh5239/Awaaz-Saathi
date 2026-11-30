"""
Context-Aware Conversation Manager & Service State Machine for Awaaz Saathi.
Supports Punjabi (pa), Hindi (hi), and English (en) across:
1. Electricity Bill Service
2. Government Scheme Discovery
3. Clinic Appointment Guidance
"""

import re
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional, Tuple

from app.schemas.api_schemas import ActionButton, ConversationMessageResponse, LanguageCode
from app.services.data_store import data_store
from app.services.intent_classifier import classifier_service

# Multilingual response templates
MESSAGES: Dict[str, Dict[LanguageCode, str]] = {
    "greeting": {
        "pa": "Sat Sri Akal! Main Awaaz Saathi haan. Dassiye, main tuhadi ki madad karaan?",
        "hi": "Namaste ji! Main Awaaz Saathi hoon. Bataiye, main aapki kya madad karoon?",
        "en": "Hello! I am Awaaz Saathi. How can I help you today?",
    },
    "clarify": {
        "pa": "Maaf karo ji, main tuhadi gall poori tarah nahi samajh paya. Kirpa karke dubara dasso, ki tusi bijli da bill, sarkari yojana, ya clinic appointment baare puchhna chahunde ho?",
        "hi": "Maaf kijiye ji, main aapki baat poori tarah nahi samajh paya. Kripya dobara batayein, kya aap bijli ka bill, sarkari yojana, ya clinic appointment ke baare mein poochna chahte hain?",
        "en": "Sorry, I did not fully understand that. Please try again—would you like help with an electricity bill, government schemes, or a clinic appointment?",
    },
    "ask_account": {
        "pa": "Zaroor ji. Apna 10-digit account number dassiye.",
        "hi": "Zaroor ji. Apna 10-digit account number batayein.",
        "en": "Sure! Please tell me your 10-digit electricity account number.",
    },
    "invalid_account": {
        "pa": "Main eh number sahi tarah nahi sun paya. Kirpa karke sirf 10-digit account number dubara dasso (jaise 1234567890).",
        "hi": "Main yeh number sahi tarah nahi sun paya. Kripya sirf 10-digit account number dobara batayein (jaise 1234567890).",
        "en": "I could not catch a valid 10-digit account number. Please repeat only your 10-digit account number (e.g., 1234567890).",
    },
    "account_not_found": {
        "pa": "Eh account number demo records vich nahi milya. Kirpa karke sample number 1234567890 ya 9876543210 try karo.",
        "hi": "Yeh account number demo records mein nahi mila. Kripya sample number 1234567890 ya 9876543210 try karein.",
        "en": "This account number was not found in our demo records. Please try a sample number like 1234567890 or 9876543210.",
    },
    "ask_role": {
        "pa": "Zaroor ji! Sahi sarkari yojana labhan layi dasso, tusi kisan ho, student ho, dukandar ho, ya koi hor?",
        "hi": "Zaroor ji! Sahi sarkari yojana dhoondhne ke liye batayein, kya aap kisan hain, student hain, dukandar hain, ya koi aur?",
        "en": "Sure! To find suitable government schemes, are you a farmer, student, shopkeeper, or other?",
    },
    "ask_state": {
        "pa": "Tusi kis rajya (state) vich rehnde ho? Jaise Punjab, Haryana, ya koi hor?",
        "hi": "Aap kis rajya (state) mein rehte hain? Jaise Punjab, Haryana, ya koi aur?",
        "en": "Which state do you live in? For example, Punjab, Haryana, or another state?",
    },
    "ask_income": {
        "pa": "Tuhade parivar di salana aamdan (annual income) lagbhag kinni hai?",
        "hi": "Aapke parivar ki salana aamdani (annual income) lagbhag kitni hai?",
        "en": "What is your approximate annual family income?",
    },
    "ask_assistance": {
        "pa": "Tusi kis tarah di madad labh rahe ho? Kheti, padhai, sehat, mahila, vyapar, ya ghar?",
        "hi": "Aap kis tarah ki madad dhoondh rahe hain? Kheti, padhai, sehat, mahila, vyapar, ya ghar?",
        "en": "What type of assistance are you looking for? Farmer, education, healthcare, women, small business, or housing?",
    },
    "ask_clinic": {
        "pa": "Zaroor ji. Tusi kis clinic vich appointment book karni hai?",
        "hi": "Zaroor ji. Aapko kis clinic mein appointment book karni hai?",
        "en": "Sure! Which clinic would you like to book an appointment at?",
    },
    "ask_date": {
        "pa": "Tusi kis tarikh (date) nu jana chahunde ho? Jaise 'tomorrow' ya '30 November 2026'.",
        "hi": "Aap kis tarikh (date) ko jaana chahte hain? Jaise 'tomorrow' ya '30 November 2026'.",
        "en": "What preferred date would you like? For example, 'tomorrow' or '30 November 2026'.",
    },
    "invalid_date": {
        "pa": "Eh tarikh sahi nahi lagdi ya purani hai. Kirpa karke aage di sahi tarikh dasso (jaise 'tomorrow' ya '05 December 2026').",
        "hi": "Yeh tarikh sahi nahi lagti ya beet chuki hai. Kripya aage ki sahi tarikh batayein (jaise 'tomorrow' ya '05 December 2026').",
        "en": "That date seems invalid or in the past. Please provide an upcoming date (e.g., 'tomorrow' or '05 December 2026').",
    },
    "ask_time": {
        "pa": "Tusi kis samay (time) jana pasand karoge? Jaise 10:00 AM ya 04:00 PM.",
        "hi": "Aap kis samay (time) jaana pasand karenge? Jaise 10:00 AM ya 04:00 PM.",
        "en": "What preferred time works best for you? For example, 10:00 AM or 04:00 PM.",
    },
    "invalid_time": {
        "pa": "Eh samay (time) sahi nahi lagda. Kirpa karke sahi samay dasso (jaise 10:00 AM, 04:30 PM, ya morning/evening).",
        "hi": "Yeh samay (time) sahi nahi lagta. Kripya sahi samay batayein (jaise 10:00 AM, 04:30 PM, ya morning/evening).",
        "en": "That time format seems invalid. Please provide a valid time (e.g., 10:00 AM, 04:30 PM, or morning).",
    },
    "invalid_clinic": {
        "pa": "Kirpa karke clinic da sahi naam dasso (jaise City Care Clinic).",
        "hi": "Kripya clinic ka sahi naam batayein (jaise City Care Clinic).",
        "en": "Please provide a valid clinic name (e.g., City Care Clinic).",
    },
    "ask_patient": {
        "pa": "Mareez (patient) da naam ki hai?",
        "hi": "Mareez (patient) ka naam kya hai?",
        "en": "What is the patient's name?",
    },
    "cancelled": {
        "pa": "Theek hai ji, eh request cancel kar ditti gayi hai. Hor ki madad karaan?",
        "hi": "Theek hai ji, yeh request cancel kar di gayi hai. Aur kya madad karoon?",
        "en": "Okay, this request has been cancelled. How else can I help you?",
    },
    "no_repeat": {
        "pa": "Haje tak koi pichhla jawab nahi hai. Kirpa karke apna sawal puchho.",
        "hi": "Abhi tak koi pichhla jawab nahi hai. Kripya apna sawal poochhein.",
        "en": "There is no previous response to repeat yet. Please ask a question.",
    },
}


YES_WORDS = {"haan", "han", "haanji", "yes", "sahi", "correct", "ok", "okay", "confirm", "bilkul", "theek", "ਹਾਂ", "हां"}
NO_WORDS = {"nahi", "na", "no", "galat", "wrong", "change", "badlo", "cancel", "ਨਹੀਂ", "नहीं"}


def _is_yes(text: str) -> bool:
    tokens = set(re.findall(r"[\w\u0A00-\u0A7F\u0900-\u097F]+", text.lower()))
    return bool(tokens & YES_WORDS)


def _is_no(text: str) -> bool:
    tokens = set(re.findall(r"[\w\u0A00-\u0A7F\u0900-\u097F]+", text.lower()))
    return bool(tokens & NO_WORDS)


def _extract_10_digit_number(text: str) -> Optional[str]:
    digits = re.sub(r"\D", "", text)
    if len(digits) == 10:
        return digits
    match = re.search(r"\b(\d{10})\b", re.sub(r"[\s\-]", "", text))
    return match.group(1) if match else None


def _parse_date_input(text: str) -> Optional[str]:
    t = text.strip().lower()
    today = datetime.now().date()

    if any(w in t for w in ["today", "aaj", "ਅੱਜ", "आज"]):
        return today.strftime("%d %B %Y")
    if any(w in t for w in ["tomorrow", "kal", "ਭਲਕੇ", "कल"]):
        return (today + timedelta(days=1)).strftime("%d %B %Y")

    for fmt in ("%d %B %Y", "%d %b %Y", "%Y-%m-%d", "%d-%m-%Y", "%d/%m/%Y", "%d %B", "%d %b"):
        try:
            parsed = datetime.strptime(text.strip(), fmt)
            if "%Y" not in fmt:
                parsed = parsed.replace(year=today.year)
            if parsed.date() < today:
                return None
            return parsed.strftime("%d %B %Y")
        except ValueError:
            continue
    return None


def _parse_time_input(text: str) -> Optional[str]:
    t = text.strip().lower()
    if not t:
        return None
    if any(w in t for w in ["morning", "subah", "sawere", "ਸਵੇਰੇ", "सुबह"]):
        return "10:00 AM"
    if any(w in t for w in ["afternoon", "dopahar", "dupehre", "ਦੁਪਹਿਰ", "दोपहर"]):
        return "02:00 PM"
    if any(w in t for w in ["evening", "shaam", "sham", "ਸ਼ਾਮ", "शाम"]):
        return "05:00 PM"

    # Match 12-hour or 24-hour times, or Punjabi "10 vajje" / Hindi "10 baje"
    match = re.search(r"\b(\d{1,2})(?::(\d{2}))?\s*(am|pm|vajje|vaje|baje)?\b", t)
    if not match:
        return None
    hour = int(match.group(1))
    minute = int(match.group(2) or 0)
    meridiem = match.group(3)

    if minute > 59:
        return None
    if meridiem in ("am", "pm"):
        if hour < 1 or hour > 12:
            return None
        return f"{hour:02d}:{minute:02d} {meridiem.upper()}"
    if hour > 23:
        return None
    if hour == 0:
        return f"12:{minute:02d} AM"
    if hour < 12:
        # Default clinic daytime hours if am/pm omitted (e.g. "10 vajje" -> 10:00 AM, "4 vajje" -> 04:00 PM)
        suffix = "AM" if hour >= 8 else "PM"
        return f"{hour:02d}:{minute:02d} {suffix}"
    if hour == 12:
        return f"12:{minute:02d} PM"
    return f"{hour - 12:02d}:{minute:02d} PM"


def _extract_income(text: str) -> Optional[int]:
    t = text.lower().replace(",", "")
    if "under 1" in t or "1 lakh" in t or "kam" in t or "low" in t:
        return 90000
    if "1-3" in t or "2 lakh" in t or "3 lakh" in t or "medium" in t:
        return 220000
    if "above 3" in t or "5 lakh" in t or "high" in t:
        return 450000
    nums = re.findall(r"\d+", t)
    if nums:
        val = int(nums[0])
        if val < 100:  # likely in lakhs, e.g., "2" -> 200000
            return val * 100000
        return val
    return None


class ConversationManager:
    def __init__(self) -> None:
        self.sessions: Dict[str, Dict[str, Any]] = {}

    def _get_session(self, session_id: str) -> Dict[str, Any]:
        if session_id not in self.sessions:
            self.sessions[session_id] = {
                "active_service": None,
                "step": None,
                "slots": {},
                "last_reply": None,
                "last_structured": None,
            }
        return self.sessions[session_id]

    def reset_session(self, session_id: str) -> None:
        self.sessions[session_id] = {
            "active_service": None,
            "step": None,
            "slots": {},
            "last_reply": None,
            "last_structured": None,
        }

    def _home_actions(self, lang: LanguageCode) -> List[ActionButton]:
        if lang == "pa":
            return [
                ActionButton(label="Bijli Da Bill", value="Mera bijli da bill check karo", action="send_text", variant="secondary"),
                ActionButton(label="Sarkari Yojanavan", value="Mere layi kehri government scheme hai", action="send_text", variant="secondary"),
                ActionButton(label="Clinic Appointment", value="Clinic appointment book karni hai", action="send_text", variant="secondary"),
            ]
        if lang == "hi":
            return [
                ActionButton(label="Bijli Ka Bill", value="Mera bijli ka bill check karo", action="send_text", variant="secondary"),
                ActionButton(label="Sarkari Yojana", value="Sarkari yojana ke baare mein batao", action="send_text", variant="secondary"),
                ActionButton(label="Clinic Appointment", value="Clinic appointment book karni hai", action="send_text", variant="secondary"),
            ]
        return [
            ActionButton(label="Electricity Bill", value="Check my electricity bill", action="send_text", variant="secondary"),
            ActionButton(label="Govt Schemes", value="Tell me about government schemes", action="send_text", variant="secondary"),
            ActionButton(label="Clinic Appointment", value="Book a clinic appointment", action="send_text", variant="secondary"),
        ]

    def _post_service_actions(self, lang: LanguageCode) -> List[ActionButton]:
        return [
            ActionButton(
                label="Dubara suno" if lang == "pa" else ("Dobara suno" if lang == "hi" else "Repeat"),
                value="repeat",
                action="repeat",
                variant="secondary",
            ),
            ActionButton(
                label="Hor sawal puchho" if lang == "pa" else ("Aur sawal poochhein" if lang == "hi" else "Ask another question"),
                value="reset",
                action="reset",
                variant="primary",
            ),
            ActionButton(
                label="Home" if lang == "en" else "Ghare jao (Home)",
                value="home",
                action="reset",
                variant="ghost",
            ),
        ]

    def handle_message(
        self,
        session_id: str,
        text: str,
        language: LanguageCode = "pa",
        action: Optional[str] = None,
    ) -> ConversationMessageResponse:
        session = self._get_session(session_id)

        if action == "reset":
            self.reset_session(session_id)
            reply = MESSAGES["greeting"][language]
            return ConversationMessageResponse(
                session_id=session_id,
                reply_text=reply,
                language=language,
                intent="greeting",
                confidence=1.0,
                inference_source="deterministic_fallback",
                active_service=None,
                step=None,
                quick_actions=self._home_actions(language),
            )

        if action == "repeat":
            reply = session.get("last_reply") or MESSAGES["no_repeat"][language]
            return ConversationMessageResponse(
                session_id=session_id,
                reply_text=reply,
                language=language,
                intent="repeat_response",
                confidence=1.0,
                inference_source="deterministic_fallback",
                active_service=session.get("active_service"),
                step=session.get("step"),
                quick_actions=self._post_service_actions(language) if session.get("last_reply") else self._home_actions(language),
                structured_data=session.get("last_structured"),
            )

        # Classify intent via GRU (or deterministic fallback)
        intent, confidence, _, detected_lang, source, needs_clarification, _ = classifier_service.predict(text)

        # Handle global repeat / language switch / cancel even mid-flow
        if intent == "repeat_response" and not session["active_service"]:
            reply = session.get("last_reply") or MESSAGES["no_repeat"][language]
            return ConversationMessageResponse(
                session_id=session_id,
                reply_text=reply,
                language=language,
                intent=intent,
                confidence=confidence,
                inference_source=source,
                quick_actions=self._home_actions(language),
                structured_data=session.get("last_structured"),
            )

        if intent == "change_language" and (
            not session["active_service"]
            or any(w in text.lower() for w in ["language", "bhasha", "boli", "zaban", "punjabi", "hindi", "english", "angrezi"])
        ):
            new_lang: LanguageCode = language
            low = text.lower()
            if "hindi" in low or "हिंदी" in low:
                new_lang = "hi"
            elif "english" in low or "angrezi" in low:
                new_lang = "en"
            elif "punjabi" in low or "ਪੰਜਾਬੀ" in low:
                new_lang = "pa"
            lang_names = {"pa": "Punjabi", "hi": "Hindi", "en": "English"}
            reply = (
                f"Bhasha {lang_names[new_lang]} set kar ditti gayi hai. Dassiye, ki madad karaan?"
                if new_lang == "pa"
                else (
                    f"Bhasha {lang_names[new_lang]} set kar di gayi hai. Bataiye, kya madad karoon?"
                    if new_lang == "hi"
                    else f"Language switched to {lang_names[new_lang]}. How can I help you?"
                )
            )
            session["last_reply"] = reply
            return ConversationMessageResponse(
                session_id=session_id,
                reply_text=reply,
                language=new_lang,
                intent=intent,
                confidence=confidence,
                inference_source=source,
                active_service=session.get("active_service"),
                step=session.get("step"),
                quick_actions=self._home_actions(new_lang),
            )

        # If currently in an active multi-turn service flow, continue that state machine
        if session["active_service"] == "electricity_bill":
            return self._handle_electricity_flow(session_id, session, text, language, intent, confidence, source)
        if session["active_service"] == "government_scheme":
            return self._handle_scheme_flow(session_id, session, text, language, intent, confidence, source)
        if session["active_service"] == "clinic_appointment":
            return self._handle_clinic_flow(session_id, session, text, language, intent, confidence, source)

        # Otherwise, route based on predicted intent
        if needs_clarification:
            reply = MESSAGES["clarify"][language]
            session["last_reply"] = reply
            return ConversationMessageResponse(
                session_id=session_id,
                reply_text=reply,
                language=language,
                intent=intent,
                confidence=confidence,
                inference_source=source,
                quick_actions=self._home_actions(language),
            )

        if intent == "greeting":
            reply = MESSAGES["greeting"][language]
            session["last_reply"] = reply
            return ConversationMessageResponse(
                session_id=session_id,
                reply_text=reply,
                language=language,
                intent=intent,
                confidence=confidence,
                inference_source=source,
                quick_actions=self._home_actions(language),
            )

        if intent == "electricity_bill":
            session["active_service"] = "electricity_bill"
            session["step"] = "ask_account"
            session["slots"] = {}
            # Check if user already included a 10-digit account number in the initial request
            maybe_num = _extract_10_digit_number(text)
            if maybe_num:
                return self._handle_electricity_flow(session_id, session, maybe_num, language, intent, confidence, source)
            reply = MESSAGES["ask_account"][language]
            session["last_reply"] = reply
            return ConversationMessageResponse(
                session_id=session_id,
                reply_text=reply,
                language=language,
                intent=intent,
                confidence=confidence,
                inference_source=source,
                active_service="electricity_bill",
                step="ask_account",
                quick_actions=[
                    ActionButton(label="Sample: 1234567890", value="1234567890", action="send_text", variant="secondary"),
                    ActionButton(label="Sample: 9876543210", value="9876543210", action="send_text", variant="secondary"),
                ],
            )

        if intent == "government_scheme":
            session["active_service"] = "government_scheme"
            session["step"] = "ask_role"
            session["slots"] = {}
            reply = MESSAGES["ask_role"][language]
            session["last_reply"] = reply
            return ConversationMessageResponse(
                session_id=session_id,
                reply_text=reply,
                language=language,
                intent=intent,
                confidence=confidence,
                inference_source=source,
                active_service="government_scheme",
                step="ask_role",
                quick_actions=[
                    ActionButton(label="Farmer (Kisan)", value="farmer", action="send_text", variant="secondary"),
                    ActionButton(label="Student", value="student", action="send_text", variant="secondary"),
                    ActionButton(label="Shopkeeper (Dukandar)", value="shopkeeper", action="send_text", variant="secondary"),
                    ActionButton(label="Other", value="other", action="send_text", variant="secondary"),
                ],
            )

        if intent == "clinic_appointment":
            session["active_service"] = "clinic_appointment"
            session["step"] = "ask_clinic"
            session["slots"] = {}
            reply = MESSAGES["ask_clinic"][language]
            session["last_reply"] = reply
            clinics = data_store.list_clinics()
            return ConversationMessageResponse(
                session_id=session_id,
                reply_text=reply,
                language=language,
                intent=intent,
                confidence=confidence,
                inference_source=source,
                active_service="clinic_appointment",
                step="ask_clinic",
                quick_actions=[
                    ActionButton(label=c["name"], value=c["name"], action="send_text", variant="secondary")
                    for c in clinics
                ],
            )

        reply = MESSAGES["clarify"][language]
        session["last_reply"] = reply
        return ConversationMessageResponse(
            session_id=session_id,
            reply_text=reply,
            language=language,
            intent=intent,
            confidence=confidence,
            inference_source=source,
            quick_actions=self._home_actions(language),
        )

    def _handle_electricity_flow(
        self,
        session_id: str,
        session: Dict[str, Any],
        text: str,
        lang: LanguageCode,
        intent: str,
        confidence: float,
        source: Any,
    ) -> ConversationMessageResponse:
        step = session["step"]

        if step == "ask_account":
            acc = _extract_10_digit_number(text)
            if not acc:
                reply = MESSAGES["invalid_account"][lang]
                session["last_reply"] = reply
                return ConversationMessageResponse(
                    session_id=session_id,
                    reply_text=reply,
                    language=lang,
                    intent="electricity_bill",
                    confidence=confidence,
                    inference_source=source,
                    active_service="electricity_bill",
                    step="ask_account",
                    quick_actions=[
                        ActionButton(label="Sample: 1234567890", value="1234567890", action="send_text", variant="secondary"),
                        ActionButton(label="Cancel", value="reset", action="reset", variant="ghost"),
                    ],
                )
            session["slots"]["account_number"] = acc
            session["step"] = "confirm_account"
            if lang == "pa":
                reply = f"Tusi {acc} dassya hai. Ki eh sahi hai?"
            elif lang == "hi":
                reply = f"Aapne {acc} bataya hai. Kya yeh sahi hai?"
            else:
                reply = f"You said account number {acc}. Is this correct?"
            session["last_reply"] = reply
            return ConversationMessageResponse(
                session_id=session_id,
                reply_text=reply,
                language=lang,
                intent="electricity_bill",
                confidence=1.0,
                inference_source=source,
                active_service="electricity_bill",
                step="confirm_account",
                quick_actions=[
                    ActionButton(
                        label="Confirm" if lang == "en" else "Haan, sahi hai (Confirm)",
                        value="yes",
                        action="send_text",
                        variant="primary",
                    ),
                    ActionButton(
                        label="Change number" if lang == "en" else "Number badlo (Change)",
                        value="change",
                        action="send_text",
                        variant="danger",
                    ),
                ],
            )

        if step == "confirm_account":
            if _is_no(text):
                session["step"] = "ask_account"
                session["slots"].pop("account_number", None)
                reply = MESSAGES["ask_account"][lang]
                session["last_reply"] = reply
                return ConversationMessageResponse(
                    session_id=session_id,
                    reply_text=reply,
                    language=lang,
                    intent="electricity_bill",
                    confidence=1.0,
                    inference_source=source,
                    active_service="electricity_bill",
                    step="ask_account",
                    quick_actions=[
                        ActionButton(label="Sample: 1234567890", value="1234567890", action="send_text", variant="secondary"),
                    ],
                )
            if not _is_yes(text):
                # Maybe they spoke a corrected 10-digit number directly
                new_acc = _extract_10_digit_number(text)
                if new_acc:
                    session["step"] = "ask_account"
                    return self._handle_electricity_flow(session_id, session, new_acc, lang, intent, confidence, source)
                acc = session["slots"]["account_number"]
                reply = (
                    f"Kirpa karke confirm karo: ki {acc} sahi hai?"
                    if lang == "pa"
                    else (
                        f"Kripya confirm karein: kya {acc} sahi hai?"
                        if lang == "hi"
                        else f"Please confirm: is {acc} correct?"
                    )
                )
                return ConversationMessageResponse(
                    session_id=session_id,
                    reply_text=reply,
                    language=lang,
                    intent="electricity_bill",
                    confidence=1.0,
                    inference_source=source,
                    active_service="electricity_bill",
                    step="confirm_account",
                    quick_actions=[
                        ActionButton(label="Confirm", value="yes", action="send_text", variant="primary"),
                        ActionButton(label="Change number", value="change", action="send_text", variant="danger"),
                    ],
                )

            # Confirmed -> lookup simulated JSON
            acc = session["slots"]["account_number"]
            bill = data_store.find_bill_by_account(acc)
            if not bill:
                session["step"] = "ask_account"
                reply = MESSAGES["account_not_found"][lang]
                session["last_reply"] = reply
                return ConversationMessageResponse(
                    session_id=session_id,
                    reply_text=reply,
                    language=lang,
                    intent="electricity_bill",
                    confidence=1.0,
                    inference_source=source,
                    active_service="electricity_bill",
                    step="ask_account",
                    quick_actions=[
                        ActionButton(label="1234567890", value="1234567890", action="send_text", variant="secondary"),
                        ActionButton(label="9876543210", value="9876543210", action="send_text", variant="secondary"),
                    ],
                )

            if lang == "pa":
                reply = f"Tuhada bill {bill['bill_amount']} rupaye hai, te last date {bill['due_date']} hai."
            elif lang == "hi":
                reply = f"Aapka bill {bill['bill_amount']} rupaye hai, aur last date {bill['due_date']} hai."
            else:
                reply = f"Your electricity bill is Rs. {bill['bill_amount']}, and the due date is {bill['due_date']}."

            structured = {"type": "electricity_bill", "bill": bill, "is_demo": True}
            session["active_service"] = None
            session["step"] = None
            session["last_reply"] = reply
            session["last_structured"] = structured
            return ConversationMessageResponse(
                session_id=session_id,
                reply_text=reply,
                language=lang,
                intent="electricity_bill",
                confidence=1.0,
                inference_source=source,
                active_service=None,
                step="completed",
                quick_actions=self._post_service_actions(lang),
                structured_data=structured,
            )

        self.reset_session(session_id)
        return self.handle_message(session_id, text, lang)

    def _handle_scheme_flow(
        self,
        session_id: str,
        session: Dict[str, Any],
        text: str,
        lang: LanguageCode,
        intent: str,
        confidence: float,
        source: Any,
    ) -> ConversationMessageResponse:
        step = session["step"]
        low = text.lower()

        if step == "ask_role":
            role = "other"
            if any(w in low for w in ["farmer", "kisan", "kisaan", "kheti"]):
                role = "farmer"
            elif any(w in low for w in ["student", "vidyarthi", "padhai", "college", "school"]):
                role = "student"
            elif any(w in low for w in ["shopkeeper", "dukandar", "dukan", "business", "vendor"]):
                role = "shopkeeper"
            session["slots"]["role"] = role
            session["step"] = "ask_state"
            reply = MESSAGES["ask_state"][lang]
            session["last_reply"] = reply
            return ConversationMessageResponse(
                session_id=session_id,
                reply_text=reply,
                language=lang,
                intent="government_scheme",
                confidence=1.0,
                inference_source=source,
                active_service="government_scheme",
                step="ask_state",
                quick_actions=[
                    ActionButton(label="Punjab", value="Punjab", action="send_text", variant="secondary"),
                    ActionButton(label="Haryana", value="Haryana", action="send_text", variant="secondary"),
                    ActionButton(label="Uttar Pradesh", value="Uttar Pradesh", action="send_text", variant="secondary"),
                    ActionButton(label="Other State", value="all", action="send_text", variant="secondary"),
                ],
            )

        if step == "ask_state":
            state = text.strip()
            session["slots"]["state"] = state
            session["step"] = "ask_income"
            reply = MESSAGES["ask_income"][lang]
            session["last_reply"] = reply
            return ConversationMessageResponse(
                session_id=session_id,
                reply_text=reply,
                language=lang,
                intent="government_scheme",
                confidence=1.0,
                inference_source=source,
                active_service="government_scheme",
                step="ask_income",
                quick_actions=[
                    ActionButton(label="Under Rs. 1 Lakh", value="90000", action="send_text", variant="secondary"),
                    ActionButton(label="Rs. 1 - 3 Lakh", value="220000", action="send_text", variant="secondary"),
                    ActionButton(label="Above Rs. 3 Lakh", value="450000", action="send_text", variant="secondary"),
                ],
            )

        if step == "ask_income":
            income = _extract_income(text)
            if income is None:
                income = 200000
            session["slots"]["annual_income"] = income
            session["step"] = "ask_assistance"
            reply = MESSAGES["ask_assistance"][lang]
            session["last_reply"] = reply
            return ConversationMessageResponse(
                session_id=session_id,
                reply_text=reply,
                language=lang,
                intent="government_scheme",
                confidence=1.0,
                inference_source=source,
                active_service="government_scheme",
                step="ask_assistance",
                quick_actions=[
                    ActionButton(label="All Suitable", value="all", action="send_text", variant="primary"),
                    ActionButton(label="Farmer Support", value="farmer", action="send_text", variant="secondary"),
                    ActionButton(label="Scholarship", value="student", action="send_text", variant="secondary"),
                    ActionButton(label="Healthcare", value="healthcare", action="send_text", variant="secondary"),
                    ActionButton(label="Women Support", value="women", action="send_text", variant="secondary"),
                    ActionButton(label="Business Loan", value="business", action="send_text", variant="secondary"),
                    ActionButton(label="Housing", value="housing", action="send_text", variant="secondary"),
                ],
            )

        if step == "ask_assistance":
            assist = "all"
            for cat, kws in [
                ("farmer", ["farmer", "kisan", "kheti"]),
                ("student", ["student", "scholarship", "padhai", "education"]),
                ("healthcare", ["health", "sehat", "medical", "hospital"]),
                ("women", ["women", "mahila"]),
                ("business", ["business", "vyapar", "shop", "loan"]),
                ("housing", ["housing", "ghar", "awas", "house"]),
            ]:
                if any(k in low for k in kws):
                    assist = cat
                    break

            matched = data_store.match_schemes(
                role=session["slots"].get("role", "other"),
                state=session["slots"].get("state", "Punjab"),
                annual_income=session["slots"].get("annual_income", 200000),
                assistance_type=assist,
            )

            count = len(matched)
            if lang == "pa":
                reply = (
                    f"Tuhade jawab de aadhar te {count} sarkari yojanavan milian han. "
                    "Eh prototype guidance hai: je tusi eligibility conditions puriyan karde ho, taan ehna vich madad mil sakdi hai."
                )
            elif lang == "hi":
                reply = (
                    f"Aapke jawab ke aadhar par {count} sarkari yojanayein mili hain. "
                    "Yeh prototype guidance hai: yadi aap eligibility shartein poori karte hain, toh inse sahayata mil sakti hai."
                )
            else:
                reply = (
                    f"Based on your answers, I found {count} matching government schemes. "
                    "Note: This is prototype guidance, not official eligibility confirmation."
                )

            structured = {"type": "government_schemes", "schemes": matched, "is_demo": True}
            session["active_service"] = None
            session["step"] = None
            session["last_reply"] = reply
            session["last_structured"] = structured
            return ConversationMessageResponse(
                session_id=session_id,
                reply_text=reply,
                language=lang,
                intent="government_scheme",
                confidence=1.0,
                inference_source=source,
                active_service=None,
                step="completed",
                quick_actions=self._post_service_actions(lang),
                structured_data=structured,
            )

        self.reset_session(session_id)
        return self.handle_message(session_id, text, lang)

    def _handle_clinic_flow(
        self,
        session_id: str,
        session: Dict[str, Any],
        text: str,
        lang: LanguageCode,
        intent: str,
        confidence: float,
        source: Any,
    ) -> ConversationMessageResponse:
        step = session["step"]

        if step == "ask_clinic":
            clinic_clean = text.strip()
            if len(clinic_clean) < 2 or clinic_clean.isdigit():
                reply = MESSAGES["invalid_clinic"][lang]
                session["last_reply"] = reply
                clinics = data_store.list_clinics()
                return ConversationMessageResponse(
                    session_id=session_id,
                    reply_text=reply,
                    language=lang,
                    intent="clinic_appointment",
                    confidence=1.0,
                    inference_source=source,
                    active_service="clinic_appointment",
                    step="ask_clinic",
                    quick_actions=[
                        ActionButton(label=c["name"], value=c["name"], action="send_text", variant="secondary")
                        for c in clinics
                    ],
                )
            session["slots"]["clinic_name"] = clinic_clean
            session["step"] = "ask_date"
            reply = MESSAGES["ask_date"][lang]
            session["last_reply"] = reply
            tomorrow = (datetime.now().date() + timedelta(days=1)).strftime("%d %B %Y")
            day_after = (datetime.now().date() + timedelta(days=2)).strftime("%d %B %Y")
            return ConversationMessageResponse(
                session_id=session_id,
                reply_text=reply,
                language=lang,
                intent="clinic_appointment",
                confidence=1.0,
                inference_source=source,
                active_service="clinic_appointment",
                step="ask_date",
                quick_actions=[
                    ActionButton(label=f"Tomorrow ({tomorrow})", value=tomorrow, action="send_text", variant="secondary"),
                    ActionButton(label=day_after, value=day_after, action="send_text", variant="secondary"),
                ],
            )

        if step == "ask_date":
            parsed_date = _parse_date_input(text)
            if not parsed_date:
                reply = MESSAGES["invalid_date"][lang]
                session["last_reply"] = reply
                tomorrow = (datetime.now().date() + timedelta(days=1)).strftime("%d %B %Y")
                return ConversationMessageResponse(
                    session_id=session_id,
                    reply_text=reply,
                    language=lang,
                    intent="clinic_appointment",
                    confidence=1.0,
                    inference_source=source,
                    active_service="clinic_appointment",
                    step="ask_date",
                    quick_actions=[
                        ActionButton(label=f"Tomorrow ({tomorrow})", value=tomorrow, action="send_text", variant="secondary"),
                    ],
                )
            session["slots"]["date"] = parsed_date
            if session["slots"].get("returning_to_confirm"):
                session["slots"].pop("returning_to_confirm", None)
                return self._build_clinic_confirm_response(session_id, session, lang, source)
            session["step"] = "ask_time"
            reply = MESSAGES["ask_time"][lang]
            session["last_reply"] = reply
            return ConversationMessageResponse(
                session_id=session_id,
                reply_text=reply,
                language=lang,
                intent="clinic_appointment",
                confidence=1.0,
                inference_source=source,
                active_service="clinic_appointment",
                step="ask_time",
                quick_actions=[
                    ActionButton(label="10:00 AM", value="10:00 AM", action="send_text", variant="secondary"),
                    ActionButton(label="11:30 AM", value="11:30 AM", action="send_text", variant="secondary"),
                    ActionButton(label="04:00 PM", value="04:00 PM", action="send_text", variant="secondary"),
                ],
            )

        if step == "ask_time":
            parsed_time = _parse_time_input(text)
            if not parsed_time:
                reply = MESSAGES["invalid_time"][lang]
                session["last_reply"] = reply
                return ConversationMessageResponse(
                    session_id=session_id,
                    reply_text=reply,
                    language=lang,
                    intent="clinic_appointment",
                    confidence=1.0,
                    inference_source=source,
                    active_service="clinic_appointment",
                    step="ask_time",
                    quick_actions=[
                        ActionButton(label="10:00 AM", value="10:00 AM", action="send_text", variant="secondary"),
                        ActionButton(label="11:30 AM", value="11:30 AM", action="send_text", variant="secondary"),
                        ActionButton(label="04:00 PM", value="04:00 PM", action="send_text", variant="secondary"),
                    ],
                )
            session["slots"]["time"] = parsed_time
            if session["slots"].get("returning_to_confirm"):
                session["slots"].pop("returning_to_confirm", None)
                return self._build_clinic_confirm_response(session_id, session, lang, source)
            session["step"] = "ask_patient"
            reply = MESSAGES["ask_patient"][lang]
            session["last_reply"] = reply
            return ConversationMessageResponse(
                session_id=session_id,
                reply_text=reply,
                language=lang,
                intent="clinic_appointment",
                confidence=1.0,
                inference_source=source,
                active_service="clinic_appointment",
                step="ask_patient",
                quick_actions=[],
            )

        if step == "ask_patient":
            patient_clean = text.strip()
            if len(patient_clean) < 2 or patient_clean.isdigit():
                reply = MESSAGES["ask_patient"][lang]
                session["last_reply"] = reply
                return ConversationMessageResponse(
                    session_id=session_id,
                    reply_text=reply,
                    language=lang,
                    intent="clinic_appointment",
                    confidence=1.0,
                    inference_source=source,
                    active_service="clinic_appointment",
                    step="ask_patient",
                    quick_actions=[],
                )
            session["slots"]["patient_name"] = patient_clean
            return self._build_clinic_confirm_response(session_id, session, lang, source)

        if step == "confirm_appointment":
            low = text.lower()
            if "cancel" in low or _is_no(text) and "date" not in low and "time" not in low:
                self.reset_session(session_id)
                reply = MESSAGES["cancelled"][lang]
                return ConversationMessageResponse(
                    session_id=session_id,
                    reply_text=reply,
                    language=lang,
                    intent="clinic_appointment",
                    confidence=1.0,
                    inference_source=source,
                    quick_actions=self._home_actions(lang),
                )
            if "date" in low or "tarikh" in low:
                session["step"] = "ask_date"
                session["slots"]["returning_to_confirm"] = True
                reply = MESSAGES["ask_date"][lang]
                return ConversationMessageResponse(
                    session_id=session_id,
                    reply_text=reply,
                    language=lang,
                    intent="clinic_appointment",
                    confidence=1.0,
                    inference_source=source,
                    active_service="clinic_appointment",
                    step="ask_date",
                )
            if "time" in low or "samay" in low:
                session["step"] = "ask_time"
                session["slots"]["returning_to_confirm"] = True
                reply = MESSAGES["ask_time"][lang]
                return ConversationMessageResponse(
                    session_id=session_id,
                    reply_text=reply,
                    language=lang,
                    intent="clinic_appointment",
                    confidence=1.0,
                    inference_source=source,
                    active_service="clinic_appointment",
                    step="ask_time",
                    quick_actions=[
                        ActionButton(label="10:00 AM", value="10:00 AM", action="send_text", variant="secondary"),
                        ActionButton(label="04:00 PM", value="04:00 PM", action="send_text", variant="secondary"),
                    ],
                )
            if _is_yes(text):
                record = data_store.create_appointment(
                    clinic_name=session["slots"]["clinic_name"],
                    date_str=session["slots"]["date"],
                    time_str=session["slots"]["time"],
                    patient_name=session["slots"]["patient_name"],
                )
                ref = record["reference_number"]
                if lang == "pa":
                    reply = f"Tuhadi demo appointment confirm ho gayi hai. Reference number {ref} hai. Eh simulated booking hai te asli clinic nu nahi bheji gayi."
                elif lang == "hi":
                    reply = f"Aapki demo appointment confirm ho gayi hai. Reference number {ref} hai. Yeh simulated booking hai aur asli clinic ko nahi bheji gayi hai."
                else:
                    reply = f"Your demo appointment is confirmed with reference {ref}. Note: This is a simulated booking and has not been sent to a real clinic."

                structured = {"type": "clinic_appointment", "appointment": record, "is_demo": True}
                session["active_service"] = None
                session["step"] = None
                session["last_reply"] = reply
                session["last_structured"] = structured
                return ConversationMessageResponse(
                    session_id=session_id,
                    reply_text=reply,
                    language=lang,
                    intent="clinic_appointment",
                    confidence=1.0,
                    inference_source=source,
                    active_service=None,
                    step="completed",
                    quick_actions=self._post_service_actions(lang),
                    structured_data=structured,
                )

            return self._build_clinic_confirm_response(session_id, session, lang, source)

        self.reset_session(session_id)
        return self.handle_message(session_id, text, lang)

    def _build_clinic_confirm_response(
        self,
        session_id: str,
        session: Dict[str, Any],
        lang: LanguageCode,
        source: Any,
    ) -> ConversationMessageResponse:
        session["step"] = "confirm_appointment"
        clinic = session["slots"]["clinic_name"]
        date_str = session["slots"]["date"]
        time_str = session["slots"]["time"]
        patient = session["slots"]["patient_name"]

        if lang == "pa":
            reply = f"Tuhadi appointment {clinic} vich {date_str} nu {time_str} ({patient} layi) hai. Ki eh sahi hai?"
        elif lang == "hi":
            reply = f"Aapki appointment {clinic} mein {date_str} ko {time_str} ({patient} ke liye) hai. Kya yeh sahi hai?"
        else:
            reply = f"Your appointment at {clinic} is on {date_str} at {time_str} for {patient}. Is this correct?"

        session["last_reply"] = reply
        return ConversationMessageResponse(
            session_id=session_id,
            reply_text=reply,
            language=lang,
            intent="clinic_appointment",
            confidence=1.0,
            inference_source=source,
            active_service="clinic_appointment",
            step="confirm_appointment",
            quick_actions=[
                ActionButton(label="Confirm appointment", value="yes", action="send_text", variant="primary"),
                ActionButton(label="Change date", value="change date", action="send_text", variant="secondary"),
                ActionButton(label="Change time", value="change time", action="send_text", variant="secondary"),
                ActionButton(label="Cancel", value="cancel", action="send_text", variant="danger"),
            ],
        )


conversation_manager = ConversationManager()
