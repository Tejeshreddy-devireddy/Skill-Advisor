<div align="center">

<img src="docs/banner.svg" width="100%" alt="SkillAdvisor — Career planning for students">

### Which skills can you back up with a project?

Match your résumé to a role, find the gaps, and build a weekly plan to close them.

[![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)](services/analyzer.py)
[![Flask](https://img.shields.io/badge/Flask-123E33?style=for-the-badge&logo=flask&logoColor=white)](app.py)
[![SQLite](https://img.shields.io/badge/SQLite-086A91?style=for-the-badge&logo=sqlite&logoColor=white)](accounts.py)
[![JavaScript](https://img.shields.io/badge/JavaScript-F4C955?style=for-the-badge&logo=javascript&logoColor=202420)](static/js/)
[![Gemini optional](https://img.shields.io/badge/Gemini-Optional-7154B7?style=for-the-badge&logo=googlegemini&logoColor=white)](services/chatbot.py)

**[Quick start](#quick-start)　·　[Product tour](#product-tour)　·　[Classroom demo](#classroom-demo)　·　[Scoring](#how-scoring-works)　·　[Architecture](#architecture)**

<img src="docs/dashboard.png" width="100%" alt="Riya’s sample dashboard showing a 62% résumé score, six matched skills and four core skills to work on">

**8 career paths**　 /　 **6 languages**　 /　 **PDF, DOCX & TXT**　 /　 **No API key required**

</div>

## Product tour

Start with **Load sample** in the résumé analyzer. Choose a target role, review the evidence for each skill, then send your roadmap to the tracker.

| | Tool | What you can do |
| :--: | :-- | :-- |
| 🔎 | **Résumé analyzer** | Upload a file or paste text. See which core and bonus skills match your target role. |
| 🧪 | **Evidence Lab** | Compare a job posting with your résumé. Inspect the exact sentences behind each match and practice viva questions. |
| ✍️ | **Résumé improvement** | Review suggested edits, then paste a revised draft to measure the actual score change. |
| 🗺️ | **Learning roadmap** | Turn missing skills into weekly tasks based on your available study hours. |
| 📚 | **Tutorials** | Find video lessons for individual skills in your preferred language. |
| ✅ | **Skill quiz** | Answer multiple-choice questions and review explanations. |
| 📈 | **Learning tracker** | Import a roadmap, add personal tasks and check your progress on the dashboard. |
| 🎙️ | **Voice advisor** | Ask questions by text or voice. Preview voices, change playback speed and replay replies. |
| 📄 | **Career report** | Download a PDF with scores, skill gaps, recommendations, resources and your roadmap. |

<details>
<summary><strong>📸 Gallery · Landing page, résumé analyzer and mobile dashboard</strong></summary>

#### First visit

![Landing page with an illustrated résumé analysis and suggested next step](docs/home.png)

#### Inside the workspace

![Résumé analyzer showing the built-in sample](docs/analyzer.png)

#### On a phone

<p align="center">
  <img src="docs/mobile.png" width="320" alt="Mobile dashboard with a two-column progress grid">
</p>

</details>

<details>
<summary><strong>🌏 All career paths and supported languages</strong></summary>

| Area | Target roles |
| --- | --- |
| Software | Full-Stack Developer, Frontend Developer, Backend Developer |
| Data | Data Analyst, Data Scientist |
| Infrastructure and security | Cloud & DevOps Engineer, Cybersecurity Analyst |
| Design | UI/UX Designer |

Tutorials and the advisor support **English, Telugu, Hindi, Tamil, Malayalam and Kannada**. Speech availability depends on the browser and device. Text chat remains available when a voice is missing.

</details>

## Classroom demo

**Can two résumés match the same keywords and tell different stories?**

Open **Lab**, select **Full-Stack Developer** and enter this job description.

> We need Python, React and Docker.

Try each sample separately. These results come from the [Evidence Lab rules](services/evidence.py).

| Résumé text | Python | React | Docker | Coverage |
| --- | :---: | :---: | :---: | :---: |
| Skills include Python and React. | 🟡 Listed | 🟡 Listed | 🔴 Missing | **67%** |
| Built a dashboard using Python and React. | 🟢 Demonstrated | 🟢 Demonstrated | 🔴 Missing | **67%** |

Both samples mention two of the three skills. The second connects those skills to an action, giving an interviewer a concrete follow-up question.

> **Viva question**　What did Python handle in the dashboard, and how did React get the data?

The lab checks English keywords and synonyms against the selected role’s catalog. It looks for an action verb in the same sentence or bullet. It can miss unfamiliar wording or misread negation. A highlighted sentence still needs human review.

## How scoring works

The Evidence Lab measures coverage against a **specific job posting**. The [résumé analyzer](services/analyzer.py) calculates a separate **100-point score** against a **target role**.

| Component | Weight | What earns points |
| --- | ---: | --- |
| 🟩 Skills | **45** | Core skills contribute up to 37 points and bonus skills up to 8. |
| 🟦 Structure | **20** | Recognizable résumé sections. |
| 🟧 Impact | **20** | Quantified results contribute up to 12 points and action verbs up to 8. |
| 🟪 Formatting and contact | **15** | Email, phone number, links and document length. |

> [!NOTE]
> This score is a rule-based editing aid. It cannot predict a hiring decision. A projected improvement is an estimate until you re-score a revised draft.

## Quick start

[Open SkillAdvisor](https://tejeshreddy-devireddy.github.io/Skill-Advisor/) or run it locally below. The landing page opens while the free backend starts. Signing in may take about a minute after inactivity.

### Free hosted edition

Use the [Render blueprint](render.yaml) with a Neon Free PostgreSQL database. Enter the pooled connection string in Render’s private `DATABASE_URL` field. Keep secrets out of Git. The free build uses the built-in multilingual coach and supports neural playback of replies in their original language. The larger conversational model and translation of previous replies require the full build.

### Full academic build with Docker

Use Linux containers with a persistent volume for accounts. The build downloads roughly 1.8 GB of verified model files for [Qwen3](https://huggingface.co/unsloth/Qwen3-1.7B-GGUF) and [NLLB](https://huggingface.co/JustFrederik/nllb-200-distilled-600M-ct2-int8). Review the model terms before deployment, including NLLB’s noncommercial restrictions.

```bash
docker build -f Dockerfile.full -t skilladvisor .
docker run --rm -p 127.0.0.1:5001:8000 -v skilladvisor-data:/data -e SESSION_COOKIE_SECURE=false skilladvisor
```

For an HTTPS host, keep secure cookies enabled, mount durable storage at `/data`, and supply a private random `SECRET_KEY` in the host settings. The health check is `/health`. Never upload a personal SQLite file or .env file. The web service runs inference on the host. Microsoft neural playback sends spoken text to Microsoft. Choose a device voice to avoid online synthesis.

### Lightweight Flask setup

The following setup runs the core tools with built-in chat. It omits the local language and translation models. Use the Docker build for the complete advisor.



Clone the project and enter its directory.

```bash
git clone https://github.com/Tejeshreddy-devireddy/Skill-Advisor.git
cd Skill-Advisor
```

**macOS and Linux**

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python app.py
```

<details>
<summary><strong>Windows · PowerShell</strong></summary>

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe app.py
```

</details>

Open **[localhost:5001](http://127.0.0.1:5001/)**, choose **Get started** and create an account. SQLite initializes automatically. Flask serves the website and API together.

## Architecture

```mermaid
flowchart LR
    UI["Browser workspace"] --> API["Flask"]
    API --> Analysis["Résumé analysis and Evidence Lab"]
    API --> Study["Roadmaps and quizzes"]
    API --> PDF["PDF report"]
    API --> Advisor["Career advisor"]
    Advisor -. Optional .-> Gemini["Gemini"]
    API --> Accounts["Accounts and progress"]
    Accounts --> DB[("SQLite")]
    classDef green fill:#DDF5E8,stroke:#087557,color:#123E33
    classDef gold fill:#FFF0D6,stroke:#C47422,color:#683509
    classDef blue fill:#E4EEFF,stroke:#4374AE,color:#193F70
    class UI,API,Accounts green
    class Analysis,Study,PDF gold
    class Advisor,Gemini,DB blue
```

| Explore the source | Responsibility |
| --- | --- |
| [app.py](app.py) · [accounts.py](accounts.py) | Flask routes, sessions, account access and progress storage |
| [services/](services/) | Document parsing, scoring, evidence matching, study plans, chat and PDF generation |
| [data/](data/) | Role definitions, skill catalogs and quiz questions |
| [templates/](templates/) · [static/](static/) | Jinja pages, responsive styles, illustrations, browser speech and interactions |
| [tests/](tests/) | Python tests and JavaScript speech checks |

<details>
<summary><strong>🔐 Accounts, storage and privacy</strong></summary>

The signed-in workspace saves the latest analysis, roadmap, study goal, quiz result and tasks in `instance/accounts.sqlite3`. Sign in on another device connected to the same server to resume. The progress table excludes original uploads. The Flask dashboard, workspace and tool APIs require a signed-in session. Sessions expire after 30 minutes of inactivity. GitHub Pages serves the landing page and waits for Render before opening the signed-in app. Rebuild the static site with `python deploy/pages.py NEW_DIRECTORY` and publish the generated files to `gh-pages`.

Older browser-only records stay on the original browser until replaced. Theme, language and voice preferences stay on the device. Online voices may send spoken text to the voice provider.

</details>

<details>
<summary><strong>⚙️ Optional Gemini chat, voice settings and sessions</strong></summary>

Copy [.env.example](.env.example) to `.env` if you do not already have one. Keep that file private.

| Setting | When to use it |
| --- | --- |
| `GEMINI_API_KEY` | Enable Gemini-powered advisor replies. The résumé scoring rules work independently. |
| `SECRET_KEY` | Set a stable, private random value to keep sessions valid across server restarts. |
| `SESSION_COOKIE_SECURE=true` | Enable on HTTPS deployments. Keep Flask debug mode off. |

In **Advisor → Voice settings**, preview a voice and adjust the default 0.95× playback speed. Turn off **Speak replies** to listen on demand.

</details>

<details>
<summary><strong>🧪 Run the test suites</strong></summary>

From the project root with the virtual environment active, run the Python checks and the Node.js speech tests.

```bash
python -m unittest discover -s tests -v
node --test tests/speech.test.mjs
```

</details>

---

<div align="center">

<img src="static/images/logo-mark.svg" width="40" alt="SkillAdvisor">

**[Tejeshreddy Devireddy](https://github.com/Tejeshreddy-devireddy)**　·　[Report an issue](https://github.com/Tejeshreddy-devireddy/Skill-Advisor/issues)　·　[Back to top](#readme)

</div>
