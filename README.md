# SkillAdvisor — Smart Skill and Career Advisor

A complete, clean full-stack web application built with **Flask**, **HTML/CSS/JavaScript**, **ReportLab**, and **Web Speech API** (plus optional **Gemini API** integration).

## Features

1. **Resume Analyzer & Skill Gap Detection** — Upload PDF/DOCX/TXT or paste text, pick a target role, and instantly inspect matched vs. missing skills.
2. **Multilingual YouTube Tutorials** — Curated YouTube learning links in **English, Telugu, Hindi, Tamil, Malayalam, and Kannada**.
3. **ATS Score Breakdown** — 0–100 score across Keywords & Skills, Structure & Sections, Quantified Impact, and Formatting & Contact.
4. **AI Resume Improvement** — Prioritized content, keyword, and formatting recommendations plus copy-ready summary & bullet templates.
5. **Before & After ATS Score Comparison** — Compare your original score against projected gains or paste an updated resume to re-score live.
6. **Personalized Learning Roadmap** — Generate a week-by-week schedule tailored to missing skills, daily hours, and duration.
7. **Skill Assessment Quiz** — Interactive multiple-choice quiz with instant grading and explanations.
8. **Multilingual Text & Voice Chatbot** — Ask questions by typing or speaking (Web Speech API) and hear spoken replies in your chosen language (EN, TE, HI, TA, ML, KN).
9. **Downloadable Career Report (PDF)** — Export ATS scores, skill gaps, improvements, YouTube links, and roadmap as a formatted PDF.
10. **Daily Learning Tracker** — Import roadmap tasks or add custom goals, track completion percentage, persisted in `localStorage`.
11. **Evidence lab** — Compare a resume with a specific job description, inspect the supporting sentences, and practice viva questions for each skill.

## Classroom demonstration

In **Lab**, select Full-Stack Developer and use the job description “We need Python, React and Docker.” Try these two versions of the same resume.

| Resume | Keyword coverage | Skills with action verbs |
| --- | --- | --- |
| Skills include Python and React. | 67% | 0 of 3 |
| Built a dashboard using Python and React. | 67% | 2 of 3 |

Both versions name the same skills. Only the second describes a project. Docker stays missing in both cases.

The denominator is the set of skills in the selected role’s catalog that the job description mentions. The lab matches English keywords and synonyms, then checks for an action verb in the same sentence or bullet. This rule can miss unfamiliar wording or misread negation. A matching sentence is a starting point for a viva question, not proof of proficiency.

## Run Locally (macOS)

From the project directory, create a virtual environment and install the dependencies on the first run.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python app.py
```

Open **http://127.0.0.1:5001** (port `5001` avoids macOS AirPlay Receiver on port `5000`).

### Spoken replies

Open **Advisor → Voice settings** to preview a voice and adjust the speed. Playback starts at 0.95×. Your browser remembers the voice and speed separately for each language. Turn off **Speak replies** for manual playback using **Listen** under any advisor message.

The voice list comes from your browser and device. Automatic selection favors local voices. Voices marked **Online** may send spoken text to the voice provider. If the selected language has no matching voice, you can still use text chat.

### Optional Gemini AI Upgrade

```bash
cp .env.example .env
# Add your GEMINI_API_KEY in .env to enable Gemini-powered chat replies
```

### Run Tests

```bash
python -m unittest discover -s tests -v
node --test tests/speech.test.mjs
```

### Accounts and dashboard

Open the home page and choose **Get started**. Sign up to open the dashboard, then select a tool to enter the workspace. The local SQLite account database is created automatically in `instance/`. Analysis results, roadmaps, study goals, quiz scores and tracker tasks are saved separately for each account in the current browser. They do not sync between devices. The stateless analysis APIs remain accessible independently of the signed-in pages.

By default a server restart signs users out. For persistent sessions set a private random `SECRET_KEY` in the environment. For HTTPS deployment, enable `SESSION_COOKIE_SECURE=true` and disable Flask debug mode.
