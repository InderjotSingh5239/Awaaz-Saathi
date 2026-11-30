# Awaaz Saathi — Tuhadi Awaaz, Tuhada Digital Saathi

**Your Voice. Your Digital Companion.**

An AI-powered, multilingual, voice-first digital assistant designed for farmers, elderly citizens, small shopkeepers, and people in rural and semi-urban India with limited digital literacy.

---

## 1. Project Overview

Awaaz Saathi demonstrates how natural language processing (NLP), deep learning (PyTorch GRU sequence modeling), and browser-based speech technologies can make essential digital services accessible through natural conversation in **Punjabi**, **Hindi**, **English**, and **code-mixed** speech.

## 2. Problem Statement

Millions of citizens in rural and semi-urban India struggle with complex mobile apps, English-heavy forms, and multi-screen portals to perform everyday tasks such as checking electricity bills, discovering government welfare schemes, or booking clinic appointments.

## 3. Proposed Solution

Awaaz Saathi replaces complex navigation with a warm, trustworthy, voice-first conversational companion:
- Users tap one large microphone button and speak naturally (e.g., *"Mujhe apna bijli da bill check karna hai"*).
- A PyTorch **GRU (Gated Recurrent Unit)** sequence model classifies the user's intent.
- A context-aware state machine guides the user step-by-step, confirms critical details (such as 10-digit account numbers or appointment slots), and responds in both **spoken voice** and **large, high-contrast readable text**.

## 4. Target Users

- **Initial focus:** Punjabi-speaking users in Punjab (farmers, elderly citizens, small shopkeepers, and students).
- **Broader audience:** Hindi, Punjabi, and English speakers across rural and semi-urban India.

## 5. Main Features

- **Voice-First Interaction:** Large animated microphone button with tap-to-start/stop, listening pulse, speaking waveform, and live status labels.
- **Multilingual & Code-Mixed Support:** Punjabi (`pa-IN`), Hindi (`hi-IN`), English (`en-IN`), and natural Hinglish/Punjlish.
- **Three Core Services (Simulated Demo):**
  1. **Bijli Da Bill (Electricity Bill):** Account number capture, explicit confirmation, correction flow, and detailed bill card.
  2. **Sarkari Yojanavan (Government Schemes):** Conversational profiling (role, state, income, assistance type) matched against 6+ simulated schemes with prototype guidance disclaimers.
  3. **Clinic Appointment:** Multi-turn booking with date validation, summary confirmation, edit date/time/cancel options, and demo reference ID generation.
- **Zero Paid API Keys:** Runs 100% locally with PyTorch CPU inference and browser Web Speech APIs.
- **Accessible Design:** "Modern Indian Warm Minimalism" palette (`#FFF9F0` Warm Ivory, `#C96F4A` Terracotta, `#315B49` Deep Forest Green, `#F3C969` Soft Turmeric), large buttons, and full text-input fallback.

## 6. Technology Stack

- **Frontend:** React.js (Vite), Tailwind CSS, Lucide React, React Router, Web Speech API (`SpeechRecognition`), `SpeechSynthesis` API.
- **Backend:** Python 3.10, FastAPI, Pydantic, Uvicorn.
- **AI/ML:** PyTorch Bidirectional GRU (`IntentGRUClassifier`), custom multilingual NLP preprocessor, deterministic fallback classifier.
- **Deployment:** Docker, Docker Compose, Nginx.

## 7. System Architecture

```mermaid
flowchart TD
    User["User (Voice or Text: Punjabi / Hindi / English)"]
    UI["React + Tailwind Frontend (Port 3000)"]
    STT["Web Speech API (pa-IN / hi-IN / en-IN)"]
    TTS["SpeechSynthesis API (Audio Reply)"]
    API["FastAPI Backend (Port 8000)"]
    NLP["Multilingual NLP Preprocessor"]
    GRU["PyTorch Bidirectional GRU Intent Classifier"]
    Fallback["Deterministic Multilingual Fallback"]
    SM["Context-Aware Service State Machine"]
    Data["Simulated JSON Data (Bills, Schemes, Clinics)"]

    User --> UI
    UI --> STT
    STT --> UI
    UI -->|REST POST /api/conversation/message| API
    API --> NLP
    NLP --> GRU
    GRU -->|If model unavailable| Fallback
    GRU --> SM
    Fallback --> SM
    SM --> Data
    Data --> SM
    SM -->|Reply + Quick Actions + Result Card| UI
    UI --> TTS
    TTS --> User
```

## 7B. Three Simulated Services

All service data is **simulated local JSON data** for prototype demonstration and is **not** connected to real utility boards, government portals, or clinics:

1. **Bijli Da Bill (`backend/app/data/electricity_bills.json`):** Asks for a 10-digit account number, repeats it for explicit user confirmation, allows number correction, and displays a utility statement card with amount, due date, and consumption units.
2. **Sarkari Yojanavan (`backend/app/data/schemes.json`):** Conversationally asks role, state, annual income, and assistance category, then matches against 6 simulated schemes with **Prototype Guidance** disclaimers.
3. **Clinic Appointment (`backend/app/data/clinics.json`):** Guides clinic selection, date validation, time parsing, and patient name, summarizes for explicit confirmation (with edit date/time/cancel), and generates a `DEMO-XXXXXX` reference.

## 8. RNN / GRU Deep Learning Explanation

Awaaz Saathi uses a **Bidirectional Gated Recurrent Unit (GRU)** neural network implemented in `backend/app/models/gru_intent.py`:

- **What an RNN does:** A Recurrent Neural Network (RNN) processes an utterance token-by-token in sequence, maintaining a running *hidden state* that carries context from earlier words to later words—critical for understanding word order and code-mixed phrasing.
- **Why GRU is used:** Standard vanilla RNNs suffer from vanishing gradients on longer sequences. A **GRU** introduces **update** and **reset** gates that decide what context to retain and what to forget, achieving sequence modeling quality comparable to LSTMs with fewer parameters and fast CPU inference.
- **How embeddings work:** Each canonical token ID (from a padded sequence of length `16`) is passed through `nn.Embedding(vocab_size, 48)`, which maps discrete words into dense 48-dimensional semantic vectors learned during training.
- **How the hidden state processes a sentence:** `pack_padded_sequence` skips `<pad>` tokens so only real words update the recurrent state. Our `nn.GRU(48, 64, bidirectional=True)` reads the sequence both left-to-right and right-to-left, and concatenates the final forward and backward hidden states into a 128-dimensional sentence representation.
- **How intent classification works:** The 128-dimensional sentence vector passes through `Dropout(0.2)` and `nn.Linear(128, 7)` to produce logits over the 7 intent classes, trained with `nn.CrossEntropyLoss`. At inference time, `Softmax` converts logits to probabilities. Predictions below the `0.55` confidence threshold (or `unknown_intent`) trigger a polite clarification prompt.
- **Fallback transparency:** If PyTorch artifacts are unavailable, `IntentClassifierService` switches to a deterministic multilingual rule matcher and explicitly returns `inference_source: "deterministic_fallback"` and `model_status: "fallback_active"`—never misrepresenting fallback rules as deep learning inference.
- **Prototype Scope Note:** This model is trained on a synthetic multilingual dataset (`245` examples across 7 intents) for prototype demonstration. It is **not** production-grade and does **not** cover every regional Punjabi dialect or out-of-domain phrasing.

## 9. NLP Pipeline

Implemented in `backend/app/services/nlp_preprocessor.py`:
- **Unicode & Case Normalization:** NFC normalization, punctuation stripping, lowercasing.
- **Filler & Noise Removal:** Removes conversational fillers (`ji`, `please`, `kirpa`, `mujhe`, `da`, `ke`, `hai`, etc.).
- **Multilingual Canonical Mapping:** Maps Punjabi (Romanized & Gurmukhi), Hindi (Romanized & Devanagari), and English synonyms to shared semantic anchors (e.g., `"Mujhe apna bijli da bill check karna hai."` → `"electricity bill check"`).
- **Language Detection:** Identifies `pa`, `hi`, or `en` using script ranges and lexical markers.

## 10. Speech-to-Text and Text-to-Speech Workflow

- **Speech-to-Text (`frontend/src/services/speechRecognition.js`):** Uses `window.SpeechRecognition` / `webkitSpeechRecognition` with `pa-IN`, `hi-IN`, or `en-IN`. Includes a 12-second safety timeout, permission-denied handling, and automatic fallback notice if `pa-IN` is unsupported by the browser.
- **Text-to-Speech (`frontend/src/services/speechSynthesis.js`):** Uses `window.speechSynthesis`, cancels overlapping speech before speaking, and selects the best available regional voice.
- **Note on Microphone Access:** Browsers require a secure context (`localhost` or `HTTPS`) for microphone access. `http://localhost:3000` works out of the box; remote deployments require HTTPS.

## 11. API Endpoints

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/api/health` | Service health & GRU model load status |
| `POST` | `/api/intent/predict` | Run NLP preprocessing + GRU intent classification |
| `POST` | `/api/conversation/message` | Stateful multi-turn conversation turn |
| `GET` | `/api/electricity/bill/{account_number}` | Lookup simulated electricity bill |
| `GET` | `/api/schemes` | List all simulated government schemes |
| `POST` | `/api/schemes/match` | Match schemes against user profile |
| `GET` | `/api/clinics` | List simulated clinics |
| `GET` | `/api/appointments` | List simulated booked appointments |
| `POST` | `/api/appointments` | Create a simulated clinic appointment |

## 12. Dataset Description

`backend/training/dataset.json` contains **144+ synthetic multilingual utterances** across **7 intent classes**:
- `electricity_bill`, `government_scheme`, `clinic_appointment`, `repeat_response`, `change_language`, `greeting`, `unknown_intent`.
- Covers Romanized Punjabi, Gurmukhi, Romanized Hindi, Devanagari, English, and code-mixed sentences.

## 13. Local Installation

### Backend
```bash
cd backend
python -m venv .venv
# Windows: .venv\Scripts\activate  |  Linux/Mac: source .venv/bin/activate
pip install -r requirements.txt
python training/train_intent_model.py
uvicorn app.main:app --reload --port 8000
```

### Frontend
```bash
cd frontend
npm install
npm run dev
```
Open `http://localhost:3000`.

## 14. Docker Installation & Troubleshooting

No `.env` file or paid API key is required:
```bash
docker compose up --build
```
- Frontend: `http://localhost:3000`
- Backend API: `http://localhost:8000/api/health`

**Troubleshooting:**
- **Port already in use (`3000` or `8000`):** Stop any local Vite or Uvicorn dev servers before running `docker compose up --build`.
- **Microphone access on remote servers:** Browsers allow microphone access on `http://localhost:3000` without TLS, but remote/LAN deployments require **HTTPS** (a secure context) for `SpeechRecognition` to work.
- **Inspect container logs:** Run `docker compose logs -f backend` or `docker compose logs -f frontend`.

## 15. How to Run Tests

```bash
cd backend
pytest tests/test_api.py -v
```

## 16. Sample Test Account Numbers (Demo Electricity Board)

| Account Number | Consumer Name | Amount | Due Date | Status |
| :--- | :--- | :--- | :--- | :--- |
| `1234567890` | Harpreet Singh Gill | Rs. 850 | 30 November 2026 | Unpaid |
| `9876543210` | Gurpreet Kaur Sandhu | Rs. 1,420 | 05 December 2026 | Unpaid |
| `1122334455` | Rajinder Kumar Sharma | Rs. 520 | 28 November 2026 | Paid |
| `5566778899` | Balwinder Singh Sidhu | Rs. 2,180 | 10 December 2026 | Unpaid |
| `2468135790` | Simranjit Kaur Grewal | Rs. 690 | 02 December 2026 | Unpaid |

## 17. Limitations

- **Simulated Data Only:** Electricity bills, government scheme eligibility, and clinic appointments are local JSON simulations and are **not** connected to PSPCL, government portals, or real clinics.
- **Browser STT Support:** Web Speech API availability varies by browser (Chrome/Edge provide the best support; `pa-IN` may fall back to `hi-IN` or text input on some systems).

## 18. Future Improvements

- Fine-tuned Whisper / IndicWav2Vec on-premise ASR for offline rural dialect recognition.
- Regional Gurmukhi & Devanagari TTS neural voices.
- Integration with official APIs (e.g., Bharat BillPay, DigiLocker, ABDM).

## 19. Privacy Considerations

- Awaaz Saathi never collects passwords, OTPs, bank PINs, or payment credentials.
- Account numbers are masked in local session history and are never written to application logs.
- Voice recognition relies on the browser's Web Speech API and is clearly disclosed in the in-app Privacy modal.

## 20. Screenshots

- `[Placeholder: Homepage Voice Hero — Warm Ivory & Terracotta Microphone UI]`
- `[Placeholder: Simulated Electricity Bill Card — Demo Electricity Board]`
- `[Placeholder: Government Scheme Discovery & Clinic Appointment Summary]`

## 21. License

This project is licensed under the [MIT License](LICENSE).
# Awaaz-Saathi
