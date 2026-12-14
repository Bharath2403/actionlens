# ActionLens — Hackathon Pitch & MVP Blueprint

## Slide-by-Slide Pitch Summary

### 1. Title
**ActionLens** — *On-Device Capture, Sensor & Workflow Copilot*
Turn what you see, say, and do into automated actions—offline and in seconds.

### 2. The Problem
- Real-world tasks happen away from keyboards: whiteboards, sticky notes, flyers, receipts, hallway requests.
- People waste hours manually re-typing details into calendars, emails, and to-do apps.
- Static clock reminders interrupt you while walking or driving, and cloud AI tools fail offline while exposing private notes.

### 3. Target Users
- **Students:** Lecture slides, assignment flyers, campus deadlines, distraction-free study sessions.
- **Hybrid Professionals:** Whiteboard action items, quick post-meeting follow-ups, focus protection.
- **Freelancers & Field Workers:** Receipts, site notes, client updates on the go without reliable internet.

### 4. The Solution: One Seamless Loop
1. **Capture (Camera + Voice):** Snap any physical note/whiteboard and speak a one-line intent (*"Remind me on Friday and draft an email to Alex"*).
2. **Automate (On-Device AI):** Fuses image text + spoken intent into a structured task with deadline, context tag, and one-tap OS automations (Calendar block, Email/Message draft, Checklist).
3. **Execute (Sensors):**
   - **Walking / In Transit:** Minimal hands-free queue for quick voice tasks.
   - **Stationary at Desk:** Surfacing deep-work tasks.
   - **Flip-to-Focus:** Place the phone face-down on the desk to auto-launch a focus timer for your top task.

### 5. Why Only Mobile Can Do This
- **Camera:** Real-world visual capture via offline OCR.
- **Voice:** Hands-free capture in hallways, transit, and job sites.
- **Sensors:** Accelerometer + proximity (*Flip-to-Focus*), motion recognition, and geofencing.
- **On-Device AI:** Instant offline inference with 100% data privacy.

### 6. Feasibility & 24–48 Hour MVP Architecture
| Layer | Technology Choice | Why It Works in a Hackathon |
| :--- | :--- | :--- |
| Mobile UI | Android (Kotlin / Jetpack Compose) or Flutter | Fast camera, sensor, and intent access |
| Vision (OCR) | Google ML Kit Text Recognition | Free, accurate, runs 100% offline |
| Speech | Native SpeechRecognizer / Whisper-tiny | Built-in, low latency |
| AI Extraction | Gemini Nano / Gemma (MediaPipe) + rule fallback | Structured JSON output without cloud API keys |
| Automations | Native OS Intents (`ACTION_INSERT` Calendar, `ACTION_SENDTO` Email) | Works immediately with user's existing apps, zero OAuth setup |
| Storage | Local SQLite / Room | Instant offline persistence & search |

### 7. 60-Second Live Demo Script
1. Point the phone camera at a handwritten sticky note on the judging table (*"Submit project report & send budget to Alex by Friday"*).
2. Speak: *"Schedule 45 minutes at my desk and draft the email."*
3. Show the offline parser instantly generate the structured task + pre-filled Calendar & Email actions.
4. Flip the phone face-down on the table to trigger **Flip-to-Focus** live, then flip it back up to show logged focus time.
