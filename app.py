"""SkillAdvisor — Smart Skill and Career Advisor.

Flask backend powering:
- Resume parsing (PDF, DOCX, TXT) & role-based skill gap analysis
- Multilingual YouTube tutorials (English, Telugu, Hindi, Tamil, Malayalam, Kannada)
- ATS scoring, AI improvement suggestions, and Before/After score comparison
- Personalized learning roadmap generator
- Skill assessment quiz
- Multilingual text & voice chatbot (optional Gemini API integration)
- Downloadable Career Report PDF
"""

from __future__ import annotations

import io
import os
import json
import math
import re
import subprocess
from datetime import date

from flask import Flask, Response, g, jsonify, render_template, request, send_file

from accounts import account_required, init_accounts, saved_progress, save_progress
from config import Config
from werkzeug.utils import secure_filename
from data.quiz_bank import build_quiz
from data.roles_skills import LANGUAGES, ROLE_SKILLS
from services import local_advisor, voice
from services.analyzer import analyze_resume
from services.chatbot import AdvisorUnavailable, TEMPLATES, generate_chat_reply
from services.evidence import compare_skill_evidence
from services.pdf_report import build_career_report_pdf
from services.resume_parser import extract_text_from_upload
from services.roadmap import generate_roadmap


def create_app(test_config: dict | None = None) -> Flask:
    app = Flask(__name__)
    app.config.from_object(Config)
    if test_config and "ACCOUNTS_DATABASE" in test_config:
        app.config["DATABASE_URL"] = None
    if test_config is not None:
        app.config.update(test_config)
    init_accounts(app)

    def use_local_advisor():
        return app.config.get("LOCAL_AI", not app.testing) and local_advisor.available()


    @app.after_request
    def response_defaults(response):
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        response.headers["X-Frame-Options"] = "SAMEORIGIN"
        if request.path.startswith("/api/") or g.user is not None:
            response.cache_control.no_store = True
        return response

    @app.before_request
    def validate_api_input():
        if request.method != "POST" or not request.path.startswith("/api/"):
            return
        if request.endpoint == "api_analyze" and request.mimetype == "multipart/form-data":
            return
        data = request.get_json(silent=True)
        if not isinstance(data, dict):
            return jsonify(error="Expected a JSON object."), 400
        for key in ("role", "language", "resume_text", "job_text", "after_text", "message"):
            if key in data and not isinstance(data[key], str):
                return jsonify(error=f"Invalid {key}."), 400
        context = data.get("context", {})
        if not isinstance(context, dict):
            return jsonify(error="Invalid context."), 400
        for skills in (data.get("skills", []), data.get("missing_skills", []), context.get("missing_skills", [])):
            if not isinstance(skills, list) or len(skills) > 100 or not all(
                isinstance(skill, str) and len(skill) <= 128 for skill in skills
            ):
                return jsonify(error="Invalid skill list."), 400
        for key, low, high in (("hours_per_day", 0.5, 8), ("weeks", 1, 12),
                               ("before_score", 0, 100), ("limit", 1, 30)):
            if key not in data:
                continue
            value = data[key]
            if type(value) not in (int, float) or not low <= value <= high or not math.isfinite(value):
                return jsonify(error=f"{key} must be between {low} and {high}."), 400
            if key != "hours_per_day" and value != int(value):
                return jsonify(error=f"{key} must be a whole number."), 400

    @app.route("/")
    def index():
        return render_template("landing.html")

    @app.route("/dashboard")
    @account_required
    def dashboard():
        return render_template("dashboard.html", progress=saved_progress())

    @app.route("/workspace")
    @account_required
    def workspace():
        return render_template(
            "index.html",
            progress=saved_progress(),
            roles=list(ROLE_SKILLS.keys()),
            languages=LANGUAGES,
            local_ai=use_local_advisor(),
            greetings={lang: messages["greeting"] for lang, messages in TEMPLATES.items()},
        )

    @app.route("/health")
    def health():
        return jsonify(
            {
                "status": "ok",
                "app": app.config["APP_NAME"],
                "gemini_enabled": bool(app.config.get("GEMINI_API_KEY")),
            }
        )

    @app.route("/api/meta")
    def api_meta():
        return jsonify(
            {
                "roles": list(ROLE_SKILLS.keys()),
                "languages": LANGUAGES,
            }
        )

    @app.route("/api/analyze", methods=["POST"])
    def api_analyze():
        resume_text = ""
        if request.content_type and "multipart/form-data" in request.content_type:
            role = request.form.get("role", "Full-Stack Developer")
            lang = request.form.get("language", "en")
            resume_text = request.form.get("resume_text", "").strip()
            uploaded = request.files.get("resume_file")
            if uploaded and uploaded.filename:
                try:
                    raw = uploaded.read()
                    resume_text = extract_text_from_upload(uploaded.filename, raw)
                except ValueError as exc:
                    return jsonify({"error": str(exc)}), 400
                except Exception:
                    return jsonify({"error": "Failed to read the uploaded file. Try pasting your resume text instead."}), 400
        else:
            data = request.get_json(silent=True) or {}
            role = data.get("role", "Full-Stack Developer")
            lang = data.get("language", "en")
            resume_text = str(data.get("resume_text", "")).strip()

        if len(resume_text) < 20:
            return jsonify({"error": "Please upload a valid resume file or paste at least 20 characters of resume text."}), 400

        result = analyze_resume(resume_text=resume_text, role=role, lang_code=lang)
        save_progress("last-analysis", result)
        return jsonify(result)

    @app.route("/api/evidence", methods=["POST"])
    def api_evidence():
        data = request.get_json(silent=True)
        if not isinstance(data, dict):
            return jsonify({"error": "Send a JSON object with role, resume_text, and job_text."}), 400

        role = data.get("role")
        if not isinstance(role, str) or role.strip() not in ROLE_SKILLS:
            return jsonify({"error": "Select a supported target role."}), 400

        resume_text = data.get("resume_text")
        if not isinstance(resume_text, str) or not resume_text.strip():
            return jsonify({"error": "Paste your resume text."}), 400

        job_text = data.get("job_text")
        if not isinstance(job_text, str) or not job_text.strip():
            return jsonify({"error": "Paste the job description."}), 400

        if max(len(resume_text), len(job_text)) > 30_000:
            return jsonify({"error": "Keep each text field within 30,000 characters."}), 400

        return jsonify(compare_skill_evidence(role.strip(), resume_text, job_text))

    @app.route("/api/compare", methods=["POST"])
    def api_compare():
        data = request.get_json(silent=True) or {}
        role = data.get("role", "Full-Stack Developer")
        lang = data.get("language", "en")
        before_score = int(data.get("before_score", 0))
        after_text = str(data.get("after_text", "")).strip()

        if len(after_text) < 20:
            return jsonify({"error": "Paste your updated resume text to calculate the new ATS score."}), 400

        after_analysis = analyze_resume(resume_text=after_text, role=role, lang_code=lang)
        return jsonify(
            {
                "before": before_score,
                "after": after_analysis["ats_score"],
                "delta": after_analysis["ats_score"] - before_score,
                "after_analysis": after_analysis,
            }
        )

    @app.route("/api/roadmap", methods=["POST"])
    def api_roadmap():
        data = request.get_json(silent=True) or {}
        role = data.get("role", "Full-Stack Developer")
        missing_skills = data.get("missing_skills") or []
        hours_per_day = float(data.get("hours_per_day", 2))
        weeks = int(data.get("weeks", 4))
        lang = data.get("language", "en")

        result = generate_roadmap(
            role=role,
            missing_skills=missing_skills,
            hours_per_day=hours_per_day,
            weeks=weeks,
            lang_code=lang,
        )
        save_progress("roadmap", result)
        return jsonify(result)

    @app.route("/api/quiz", methods=["POST"])
    def api_quiz():
        data = request.get_json(silent=True) or {}
        skills = data.get("skills") or []
        if not skills:
            role = data.get("role", "Full-Stack Developer")
            skills = list(ROLE_SKILLS.get(role, ROLE_SKILLS["Full-Stack Developer"])["core"])  # type: ignore[arg-type]
        questions = build_quiz(skills=skills, limit=int(data.get("limit", 8)))
        return jsonify({"questions": questions})

    @app.route("/api/chat", methods=["POST"])
    def api_chat():
        data = request.get_json(silent=True) or {}
        message = str(data.get("message", "")).strip()
        if not message:
            return jsonify({"error": "Please enter or speak a message."}), 400
        lang = data.get("language", "en")
        context = data.get("context") or {}
        history = data.get("history", [])
        if len(message) > 4000 or not isinstance(history, list) or len(history) > 6 or any(
            not isinstance(turn, dict) or set(turn) != {"question", "answer"} or
            any(not isinstance(text, str) or len(text) > 4000 for text in turn.values())
            for turn in history
        ):
            return jsonify(error="Please shorten your message or start a new conversation."), 400
        if use_local_advisor():
            lang = lang if lang in LANGUAGES else "en"
            try:
                source = next((code for code, pattern in voice.SCRIPTS.items() if re.search(pattern, message)), "en")
                question = voice.translate(message, source, "en")
                if data.get("stream") is True:
                    def parts():
                        try:
                            for part in local_advisor.stream(question, "English", context, history):
                                yield json.dumps({"text": voice.translate(part, "en", lang)}) + "\n"
                            yield '{"done":true}\n'
                        except (OSError, KeyError, ValueError, subprocess.SubprocessError):
                            yield '{"error":"Reply interrupted. Please try again."}\n'
                    return Response(parts(), mimetype="application/x-ndjson",
                                    headers={"X-Accel-Buffering": "no"})
                answer = local_advisor.ask(question, "English", context, history)
                reply = voice.translate(answer, "en", lang)
            except (subprocess.SubprocessError, ValueError):
                return jsonify(error="Could not prepare a reply in the selected language. Please try again."), 503
            except (OSError, KeyError):
                return jsonify(error="Local advisor unavailable. Please try again in a moment."), 503
            return jsonify(reply=reply, language=lang, speech_lang=LANGUAGES[lang]["speech"], source="local")
        try:
            return jsonify(generate_chat_reply(message=message, lang_code=lang, context=context, history=history))
        except AdvisorUnavailable as error:
            return jsonify(error=str(error)), 503

    @app.post("/api/voice")
    def api_voice():
        data = request.get_json()
        lang = data.get("language")
        source = data.get("source")
        text = data.get("text")
        speed = data.get("speed", 1)
        selection = data.get("voice")
        if (lang not in voice.VOICES or not isinstance(source, str) or source not in voice.VOICES
                or not isinstance(text, str) or not 0 < len(text.strip()) <= 12000
                or type(speed) not in (float, int) or not .75 <= speed <= 1.25
                or selection not in ("device", "natural", "natural-alt")):
            return jsonify(error="Invalid voice settings."), 400
        try:
            translated = voice.translate(text, source, lang)
            if selection == "device":
                return jsonify(text=translated)
            name = voice.VOICES[lang][int(selection == "natural-alt")]
            return send_file(io.BytesIO(voice.synthesize(translated, name, speed)), mimetype="audio/mpeg")
        except (OSError, ValueError, subprocess.SubprocessError):
            return jsonify(error="Voice unavailable. Try another voice or check your connection."), 503

    @app.route("/api/report/pdf", methods=["POST"])
    def api_report_pdf():
        data = request.get_json(silent=True) or {}
        if not isinstance(data.get("analysis"), dict) or not data["analysis"]:
            return jsonify(error="Analyze a resume before downloading a report."), 400
        try:
            pdf_bytes = build_career_report_pdf(data)
        except (ValueError, TypeError, AttributeError, KeyError, IndexError):
            return jsonify(error="Invalid report data."), 400
        role_slug = str((data.get("analysis") or {}).get("role", "career")).lower().replace(" ", "-").replace("/", "-")
        filename = f"skilladvisor-{secure_filename(role_slug)[:64]}-{date.today().isoformat()}.pdf"
        return send_file(
            io.BytesIO(pdf_bytes),
            mimetype="application/pdf",
            as_attachment=True,
            download_name=filename,
        )

    return app


app = create_app()


if __name__ == "__main__":
    port = int(os.getenv("PORT", "5001"))
    app.run(host="127.0.0.1", port=port, debug=bool(app.config.get("DEBUG", True)))
