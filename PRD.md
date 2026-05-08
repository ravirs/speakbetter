# PRD: Speaking Improvement & Toastmasters Companion App

**Version:** 1.0
**Date:** 2026-03-22
**Status:** Draft
**Owner:** Ravi

---

## 1. Problem Statement

Public speaking is one of the most feared and most valuable skills in professional life, yet practice tools are fragmented and generic. Toastmasters International provides a structured path to speaking excellence, but members lack a dedicated digital companion to prepare speeches, track their progress through the Pathways curriculum, get AI feedback on delivery, and build speaking habits between club meetings.

**Key pain point:** Speakers practice in isolation with no feedback, lose track of their Pathways progress, and don't have a structured tool to improve specific weaknesses like filler words, pacing, or eye contact.

---

## 2. Target Users

- **Primary:** Toastmasters members (beginners through Advanced Communicator)
- **Secondary:** Anyone wanting to improve public speaking — job interview prep, sales pitches, executive presentations
- **Persona A:** "New Toastmaster" — joined recently, working on CC/Pathways, nervous about first speeches
- **Persona B:** "Corporate Climber" — non-Toastmaster, wants to improve for high-stakes presentations

---

## 3. Goals & Success Metrics

| Goal | Metric | Target |
|------|--------|--------|
| Improve delivery measurably | Filler words/min reduction over 30 days | ≥ 30% reduction |
| Drive consistent practice | Practice sessions/week per user | ≥ 3 sessions |
| Pathways progress tracking | % users who complete ≥ 1 project via app | ≥ 50% at 60 days |
| User satisfaction | App Store rating | ≥ 4.5 stars |

---

## 4. Core Features (MVP)

### 4.1 AI Speech Analysis
- Record speech on device (mic input)
- Real-time or post-session transcription (Whisper API)
- Automated analysis of:
  - **Filler words** (um, uh, like, so, you know) — count and heatmap
  - **Pace** (words per minute) — ideal range 120–150 WPM flagged
  - **Pause analysis** — effective pauses vs. dead air
  - **Vocabulary variety** — repeated word detection
  - **Sentiment/energy** — tone analysis via audio features

### 4.2 Pathways Progress Tracker
- Full Toastmasters Pathways curriculum mapped (all 11 paths)
- User selects their path; tracks completed projects
- Speech objective reminders before recording sessions
- Evaluator role checklist (for when user evaluates others)

### 4.3 Speech Preparation Tools
- Speech outline builder (Intro → Body → Conclusion templates)
- Timer with visual countdown (per Toastmasters time limits: Green/Yellow/Red light)
- Teleprompter mode with adjustable speed
- Speaker notes with slide-sync mode

### 4.4 Progress Dashboard
- Weekly speaking stats: sessions, words spoken, filler rate, WPM trend
- AI-generated improvement tips after each session
- Personal bests and streak tracker
- Shareable "Speaking Report" card

### 4.5 Meeting Companion Mode
- Club meeting agenda builder (TM of the Day, Table Topics, Evaluations)
- Timer function for all TM roles
- Quick notes during other speakers' speeches
- Ah Counter: tap to record filler words for others in real time

---

## 5. User Stories

- As a Toastmaster, I want to record my practice speech and get instant feedback on my filler words and pace, so I can improve before my next club meeting.
- As a new member, I want to track my Pathways projects in one place so I know exactly what I need to do next.
- As a speaker, I want to see my filler word trend over time so I can measure my improvement.
- As a meeting organizer, I want a built-in timer that signals speakers at the correct time limits.
- As a practicing speaker, I want a speech outline template so I can structure my ideas before recording.

---

## 6. Out of Scope (V1)

- Video analysis (eye contact, gestures) — Phase 2
- Club membership management
- Integration with Toastmasters International official platform (Pathways online) — pending API access
- Live coaching / human feedback marketplace

---

## 7. Tech Stack Recommendation

| Layer | Technology |
|-------|-----------|
| Mobile App | React Native (iOS + Android) |
| Speech-to-Text | OpenAI Whisper API |
| Audio Analysis | Python (librosa for prosody/pace) via backend |
| NLP / Filler Detection | spaCy + custom filler word model |
| AI Feedback | GPT-4o (structured prompting for coaching tips) |
| Backend | FastAPI (Python) |
| Database | PostgreSQL (sessions, progress) + S3 (audio files) |
| Hosting | AWS Lambda / Render |

---

## 8. MVP Scope & Phased Roadmap

### Phase 1 — MVP (10–12 weeks)
- Speech recording + transcription
- Filler word analysis + WPM analysis
- Basic Pathways tracker (manual project check-off)
- Meeting timer

### Phase 2 — Intelligence (Weeks 13–20)
- AI coaching tips after each session
- Trend charts and progress dashboard
- Speech outline builder + teleprompter
- Table Topics random topic generator

### Phase 3 — Community + Video (Weeks 21–30)
- Video recording + body language analysis (eye contact, gesture detection via MediaPipe)
- Peer review marketplace (submit speech for community feedback)
- Club group features (shared agendas, leaderboards)
- Premium tier with unlimited recording storage

---

## 9. Monetization Strategy

- **Free:** 5 speech analyses/month, basic Pathways tracker
- **Premium ($7.99/mo or $59.99/yr):** Unlimited analysis, AI coaching, trend history, video mode
- **Club Plan ($19.99/mo):** Meeting companion tools, club-wide leaderboard, group analytics
- Target: 10,000 Toastmasters members globally as initial TAM segment

---

## 10. Risks & Mitigations

| Risk | Likelihood | Mitigation |
|------|-----------|------------|
| Toastmasters TM trademark restrictions | Medium | Avoid "Toastmasters" branding; focus on general speaking improvement |
| Whisper API transcription costs at scale | Medium | Batch processing; cache transcriptions; offer on-device Whisper (small model) |
| Low conversion free → paid | Medium | Gate AI coaching (highest value feature) behind premium |
| User abandonment after a few sessions | High | Streak system, weekly challenge nudges, calendar reminders |

---

## 11. Competitive Landscape

- **Orai** — filler word detection app, no Pathways integration
- **VirtualSpeech** — VR-based, expensive, no mobile-native flow
- **Speeko** — course-based, no real-time analysis
- **Gap:** No app combines AI analysis + Toastmasters-specific Pathways tracking + meeting tools

---

## 12. Open Questions

1. Does Toastmasters International have an official API or partnership program?
2. Should video analysis be moved to MVP given falling cost of MediaPipe on-device?
3. What's the right recording length limit for free users to control storage costs?
4. Is there appetite for a desktop/web version for corporate users?
