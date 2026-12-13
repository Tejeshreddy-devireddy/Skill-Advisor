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
from datetime import date

from flask import Flask, jsonify, render_template, request, send_file

from config import Config
from data.quiz_bank import build_quiz
from data.roles_skills import LANGUAGES, ROLE_SKILLS
from services.analyzer import analyze_resume
from services.chatbot import TEMPLATES, generate_chat_reply
from services.pdf_report import build_career_report_pdf
from services.resume_parser import extract_text_from_upload
from services.roadmap import generate_roadmap


def create_app() -> Flask:
    app = Flask(__name__)
    app.config.from_object(Config)

    @app.route("/")
    def index():
        return render_template(
            "index.html",
            roles=list(ROLE_SKILLS.keys()),
            languages=LANGUAGES,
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
        return jsonify(result)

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
        return jsonify(generate_chat_reply(message=message, lang_code=lang, context=context))

    @app.route("/api/report/pdf", methods=["POST"])
    def api_report_pdf():
        data = request.get_json(silent=True) or {}
        pdf_bytes = build_career_report_pdf(data)
        role_slug = str((data.get("analysis") or {}).get("role", "career")).lower().replace(" ", "-").replace("/", "-")
        filename = f"skilladvisor-{role_slug}-{date.today().isoformat()}.pdf"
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
