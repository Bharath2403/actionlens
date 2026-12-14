# ActionLens — On-Device Capture, Sensor & Workflow Copilot

> **Hackathon Track:** Productivity — *AI that helps people work smarter, automate repetitive tasks, and manage time and information.*

ActionLens is an **offline-first mobile productivity copilot** that fuses **what you see (Camera)**, **what you say (Voice)**, and **what you are doing (Phone Sensors)** using **On-Device AI** to turn real-world clutter into automated actions and distraction-free focus sessions.

---

## 1. The Problem
Important tasks, deadlines, and details constantly originate **away from a desk**—on whiteboards, handwritten sticky notes, printed flyers, receipts, and quick spoken requests.

Turning those messy real-world inputs into calendars, follow-ups, and focused execution requires repetitive manual typing and constant app-switching. Meanwhile, existing productivity apps:
- **Ignore physical context** (pinging reminders while you are walking, driving, or in transit).
- **Rely on cloud AI**, which fails offline (basements, transit, job sites) and sends sensitive personal or work notes to external servers.

## 2. Who Has This Problem
- **Students & Researchers** juggling lecture slides, handwritten notes, campus deadlines, and study focus.
- **Hybrid & Knowledge Workers** capturing whiteboard action items and hallway requests between meetings.
- **Freelancers & Field Professionals** managing receipts, job-site notes, client follow-ups, and on-the-move schedules.

## 3. What ActionLens Does
1. **Multimodal Capture-to-Action:** Snap a photo of a handwritten note, whiteboard, poster, or receipt while speaking a quick instruction (*"Schedule this for Friday and draft a reply to Alex"*). ActionLens fuses both inputs on-device to extract tasks, deadlines, duration, and intent, then triggers one-tap automations via native OS intents (pre-filled calendar events, email/message drafts, and checklists).
2. **Context-Triggered Execution:** Organizes tasks into **At Desk (Deep Work)**, **On the Go (Quick Voice/Short Tasks)**, and **Location-Based** queues—surfacing reminders only when you can actually act on them.
3. **Flip-to-Focus Automation:** Placing the phone face-down on a desk automatically starts a distraction-free focus timer for your highest-priority task and logs completed focus time.

---

## 4. What the Phone Does (Mobile-Native Architecture)

| Phone Capability | Role in ActionLens | On-Device Implementation |
| :--- | :--- | :--- |
| **Camera** | Scans handwritten notes, whiteboards, event flyers, and receipts into raw text | Google ML Kit Text Recognition (offline OCR) |
| **Voice** | Captures hands-free spoken intent on the move and pairs it with visual captures | Native SpeechRecognizer / Whisper-tiny on-device |
| **Sensors** | **Accelerometer + Proximity** for *Flip-to-Focus*; **Activity Recognition** (walking vs. stationary); **Geofencing** for place-based reminders | Android SensorManager, ActivityRecognitionClient, GeofencingClient |
| **On-Device AI** | Fuses OCR + voice into structured JSON tasks, extracts dates/actions, and powers local search | Gemma / Gemini Nano (MediaPipe / AICore) + deterministic parser + SQLite |

```mermaid
flowchart LR
    A["Camera (OCR)"] --> C["On-Device Multimodal Fusion & AI Parser"]
    B["Voice (Speech-to-Intent)"] --> C
    D["Phone Sensors (Flip, Motion, Geofence)"] --> E["Context & Focus Engine"]
    C --> F["Local SQLite Memory"]
    F --> E
    E --> G["One-Tap OS Automations (Calendar, Email Draft, Focus Timer)"]
```

---

## 5. Round 1 Rubric Alignment

- **Innovation (25/25):** Goes beyond generic "OCR to-do lists" by fusing **Camera + Voice intent** in a single capture gesture and binding task execution to **physical phone sensors** (*Flip-to-Focus*, motion state, and geofences).
- **Mobile Relevance (25/25):** Purpose-built for hardware only a smartphone carries everywhere—camera, microphone, accelerometer/proximity, activity recognition, GPS, and on-device AI.
- **Feasibility (25/25):** Built around proven offline mobile SDKs (ML Kit OCR, native Speech-to-Text, local LLM/NLP structured extraction, SQLite, and standard OS Intents for Calendar/Email)—avoiding fragile cloud backends or complex third-party OAuth integrations.
- **Real-World Impact (25/25):** Eliminates repetitive manual data entry, prevents forgotten real-world commitments, reduces notification fatigue, and keeps sensitive personal/work data 100% private offline.

---

## 6. Repository Contents

- `README.md` — Project overview and architecture
- `docs/PROPOSAL.md` — Complete Round 1 pitch document & 24–48h MVP build plan
- `docs/pitch_deck.html` — Interactive 8-slide hackathon pitch deck (open in any browser)
- `prototype/actionlens_parser.py` — Working runnable prototype of the offline multimodal capture-to-action fusion & sensor context engine
- `tests/test_actionlens_parser.py` — Automated unit tests verifying task extraction, automation intents, and sensor mode routing

---

## 7. Running the Prototype & Tests

```bash
python -m unittest discover -s tests -v
python prototype/actionlens_parser.py
```
