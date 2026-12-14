# ActionLens — On-Device Capture, Sensor & Workflow Copilot

> **Hackathon Track:** Productivity — *AI that helps people work smarter, automate repetitive tasks, and manage time and information.*

**ActionLens** is an **offline-first mobile productivity copilot** that fuses **what you see (Camera)**, **what you say (Voice)**, and **what you are doing (Phone Sensors)** using **On-Device AI** to turn real-world clutter into automated actions and distraction-free focus sessions.

---

## 1. Problem, Users & Core Idea

### The Problem
Important tasks, deadlines, and action items constantly originate **away from a keyboard**—on whiteboards, handwritten sticky notes, printed flyers, receipts, and quick hallway conversations. Turning those scattered inputs into calendars, follow-up messages, and focused work requires repetitive manual typing and app-switching. Meanwhile, existing productivity apps:
- **Ignore physical context** (pinging desk reminders while you are walking or commuting).
- **Depend on cloud AI**, which fails offline (basements, transit, job sites) and uploads private notes to external servers.

### Who Has It
- **Students & Researchers:** Capturing lecture slides, lab tasks, assignment posters, and protecting study focus.
- **Hybrid & Knowledge Workers:** Converting whiteboard action items and post-meeting requests into calendar blocks and email drafts.
- **Freelancers & Field Professionals:** Logging receipts, site notes, and client follow-ups on the move without reliable internet.

### What the Phone Does
| Capability | Role in ActionLens | On-Device Tech |
| :--- | :--- | :--- |
| **Camera** | Reads handwritten notes, whiteboards, flyers, and receipts | Google ML Kit Text Recognition (offline OCR) |
| **Voice** | Captures hands-free spoken intent and pairs it with visual captures | Native SpeechRecognizer / Whisper-tiny |
| **Sensors** | **Accelerometer + Proximity** (*Flip-to-Focus*), **Activity Recognition** (walking vs. stationary), **Geofencing** (place triggers) | Android SensorManager, ActivityRecognitionClient, GeofencingClient |
| **On-Device AI** | Fuses OCR + speech into structured tasks, dates, context tags, and automation payloads | Gemini Nano / Gemma (MediaPipe) + deterministic parser fallback + SQLite |

---

## 2. System Architecture

ActionLens follows a **local-first, layered mobile architecture** with zero required cloud dependencies. Every stage—from raw camera/microphone capture to AI extraction, sensor evaluation, and OS automation—executes directly on the phone.

```mermaid
flowchart TD
    subgraph UI["Presentation & UX Layer"]
        U1["Capture Viewfinder + Mic"]
        U2["One-Tap Automation Sheet"]
        U3["Context-Aware Task Queue"]
        U4["Flip-to-Focus Timer View"]
    end

    subgraph CAP["Multimodal Capture Layer"]
        C1["CameraX + ML Kit Offline OCR"]
        C2["On-Device Speech-to-Text"]
    end

    subgraph AI["On-Device AI & Fusion Engine"]
        A1["Multimodal Prompt Builder"]
        A2["Local SLM / Gemini Nano + Deterministic Fallback"]
        A3["JSON Schema Validator"]
    end

    subgraph CTX["Sensor & Context Engine"]
        S1["Accelerometer + Proximity (Flip Detector)"]
        S2["Activity Recognition (Walking vs Stationary)"]
        S3["Geofence Monitor (Campus / Office / Home)"]
        S4["Context Router & Focus Controller"]
    end

    subgraph DATA["Local Persistence & OS Integration"]
        D1["Encrypted SQLite / Room DB"]
        D2["Android Native Intents (Calendar / Email / SMS)"]
        D3["Local Notification Scheduler"]
    end

    U1 --> C1
    U1 --> C2
    C1 --> A1
    C2 --> A1
    A1 --> A2 --> A3 --> D1
    A3 --> U2
    S1 --> S4
    S2 --> S4
    S3 --> S4
    D1 --> S4
    S4 --> U3
    S4 --> U4
    U2 --> D2
    S4 --> D3
```

---

## 3. End-to-End Workflows

### Workflow A: Multimodal Capture-to-Action Pipeline
How a single photo + spoken sentence turns into structured tasks and one-tap automations in under 2 seconds offline:

```mermaid
sequenceDiagram
    actor User
    participant Cam as "Camera & Mic"
    participant OCR as "ML Kit OCR / STT"
    participant AI as "On-Device AI Fusion"
    participant DB as "SQLite Memory"
    participant OS as "OS Native Intents"

    User->>Cam: Snap note + say "Schedule 45m Friday & email Alex"
    Cam->>OCR: Raw image frame + audio stream
    OCR->>AI: Extracted text + voice transcript
    AI->>AI: Fuse intent, extract due date, duration, recipient & context
    AI->>DB: Save ActionItem + AutomationIntents locally
    AI-->>User: Show One-Tap Automation Preview Sheet
    User->>OS: Tap "Add to Calendar" or "Open Email Draft"
    OS-->>User: Launches pre-filled Calendar / Email app
```

### Workflow B: Sensor-Driven Context & Flip-to-Focus State Machine
How physical phone behavior dynamically adapts the app without manual mode switching:

```mermaid
stateDiagram-v2
    [*] --> DeskOverview: App Opened (Stationary)
    DeskOverview --> OnTheGoVoice: Motion Detected (Walking)
    OnTheGoVoice --> DeskOverview: Stopped Walking (Stationary)

    DeskOverview --> LocationTriggered: Geofence Entered (Campus/Office)
    OnTheGoVoice --> LocationTriggered: Geofence Entered (Campus/Office)
    LocationTriggered --> DeskOverview: Reminder Acknowledged

    DeskOverview --> FlipToFocus: Phone Placed Face-Down (Z-axis + Proximity)
    FlipToFocus --> DeskOverview: Phone Picked Up (Log Focus Minutes)
```

---

## 4. UX Design & Screen Flows

### Core UX Principles
1. **Zero-Typing Capture:** The app opens directly to a clean camera viewfinder with one large hold-to-speak mic button—capturing real-world info takes under 3 seconds.
2. **Confirm, Don't Compose:** Users never manually type dates, subjects, or email bodies; they review a crisp preview card and tap **1-tap Approve**.
3. **Calm, Context-Matched Queue:** While walking, only short voice-ready tasks appear; while at a desk, deep-work tasks surface.
4. **Physical Commitment via Hardware:** Flipping the phone face-down removes screen temptation and starts the focus timer automatically—no tiny start/stop buttons required.

### User Journey & Screen Wireframes

```text
+---------------------------+     +---------------------------+     +---------------------------+
| 1. CAPTURE (Home Screen)  | --> | 2. ACTION PREVIEW SHEET   | --> | 3. CONTEXT QUEUE          |
+---------------------------+     +---------------------------+     +---------------------------+
|                           |     | Task: Submit budget       |     | Mode: [At Desk]           |
|   [ Live Camera Frame ]   |     | Due: Friday  | Est: 45m   |     |                           |
|   "Submit budget & specs" |     | Context: At Desk          |     | > Submit budget (45m)     |
|                           |     |                           |     |   [Calendar] [Email]      |
|  -----------------------  |     | Generated Automations:    |     |                           |
|  Voice: "Schedule 45m     |     | [+] Add Calendar Block    |     | > Finish diagram (1h)     |
|   Friday & email Alex"    |     | [+] Draft Email to Alex   |     |                           |
|                           |     |                           |     | Tip: Flip phone face-down |
|    [ Snap ]   ( Mic )     |     |  [ Save ]     [ Edit ]    |     | to start Flip-to-Focus    |
+---------------------------+     +---------------------------+     +---------------------------+
                                                                                  |
                                                                     Phone Placed Face-Down
                                                                                  v
                                                                    +---------------------------+
                                                                    | 4. FLIP-TO-FOCUS ACTIVE   |
                                                                    +---------------------------+
                                                                    | Focusing on:              |
                                                                    | "Submit budget"           |
                                                                    |                           |
                                                                    |       [ 24:18 ]           |
                                                                    |  Notifications Muted      |
                                                                    |                           |
                                                                    | Pick up phone to pause/   |
                                                                    | log completed minutes.    |
                                                                    +---------------------------+
```

---

## 5. System Design & Engineering Details

### Data Model (Local SQLite / Room Schema)

```mermaid
erDiagram
    ACTION_ITEMS ||--o{ AUTOMATION_INTENTS : generates
    ACTION_ITEMS ||--o{ FOCUS_SESSIONS : tracks

    ACTION_ITEMS {
        string id PK
        string title
        string due_hint
        int duration_minutes
        string context_tag
        string location_trigger
        string source_ocr
        string source_voice
        string status
        datetime created_at
    }

    AUTOMATION_INTENTS {
        string id PK
        string action_item_id FK
        string kind
        string summary
        string payload_json
        boolean executed
    }

    FOCUS_SESSIONS {
        string id PK
        string action_item_id FK
        datetime started_at
        datetime ended_at
        int focused_minutes
        string trigger_source
    }
```

### Key Architectural Decisions & Tradeoffs

1. **Hybrid On-Device AI + Deterministic Fallback:**
   - **Primary:** Local SLM (Gemini Nano / Gemma via MediaPipe) parses unstructured OCR + voice into structured JSON.
   - **Fallback:** A deterministic regex/NLP rule parser guarantees valid task extraction, date parsing, and recipient detection even on lower-RAM phones or malformed model outputs—ensuring **100% demo reliability**.
2. **Native OS Intents Instead of Fragile OAuth APIs:**
   - Triggering `ACTION_INSERT` (Calendar) and `ACTION_SENDTO` (Email) lets ActionLens automate the user's real calendar and mail apps immediately without server-side tokens, rate limits, or vendor lock-in.
3. **Debounced Sensor Fusion (Preventing False Triggers):**
   - *Flip-to-Focus* requires **both** negative Z-axis gravity (`z < -8.5 m/s^2`), proximity sensor `near == true`, and a **1.5-second stability window** while stationary—preventing accidental triggers inside pockets or bags.
   - *Activity & Geofence* updates use low-power OS callbacks rather than continuous GPS polling to minimize battery drain.
4. **Offline & Privacy Guarantees:**
   - Zero raw images, OCR strings, or voice transcripts leave the device.
   - Local full-text/semantic indexing in SQLite enables instant offline search across captured notes.

### Target Performance & Reliability Budgets
- **OCR + Speech-to-Intent Latency:** `< 1.5s` end-to-end on mid-range mobile devices.
- **Offline Availability:** `100%` of capture, parsing, queueing, and Flip-to-Focus features work in Airplane Mode.
- **Battery Impact:** Passive/debounced sensor listeners only active when foregrounded or during an active focus/geofence session.

---

## 6. Round 1 Rubric Alignment

| Criterion | Weight | How ActionLens Delivers |
| :--- | :---: | :--- |
| **Innovation** | 25 | Fuses **Camera + Voice** in one gesture and binds execution to **physical phone sensors** (*Flip-to-Focus*, motion state, geofencing). |
| **Mobile Relevance** | 25 | Purpose-built for hardware only a pocket device carries everywhere (camera, mic, accelerometer/proximity, GPS, NPU). |
| **Feasibility** | 25 | Built on proven offline mobile SDKs (ML Kit, SpeechRecognizer, local SLM + rule fallback, SQLite, OS Intents) with working prototype code. |
| **Real-World Impact** | 25 | Eliminates repetitive manual entry, captures away-from-desk commitments, protects deep focus, and preserves complete data privacy. |

---

## 7. Repository Structure & Running the Prototype

```text
actionlens/
├── README.md                        # System architecture, workflows, UX & system design
├── docs/
│   ├── PROPOSAL.md                  # Round 1 pitch summary & 24-48h MVP plan
│   └── pitch_deck.html              # Interactive 8-slide HTML pitch deck
├── prototype/
│   └── actionlens_parser.py         # Working offline multimodal fusion & sensor engine
└── tests/
    └── test_actionlens_parser.py    # Unit tests for fusion, automations & sensor routing
```

Run the prototype and automated tests locally (Python 3.10+, zero external dependencies):

```bash
python -m unittest discover -s tests -v
python prototype/actionlens_parser.py
```
