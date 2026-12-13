import json, io, zipfile
from xml.etree import ElementTree
from services.analyzer import analyze_resume
from services.evidence import compare_skill_evidence
from services.chatbot import generate_chat_reply
from services.roadmap import generate_roadmap
from data.quiz_bank import build_quiz
from data.roles_skills import ROLE_SKILLS

def extract(name, raw):
    if name.endswith('.pdf'):
        from pypdf import PdfReader
        doc=PdfReader(io.BytesIO(raw))
        return '\n'.join(page.extract_text() for page in list(doc.pages)[:40])
    if name.endswith('.docx'):
        with zipfile.ZipFile(io.BytesIO(raw)) as doc:
            if doc.getinfo('word/document.xml').file_size>16000000: raise ValueError()
            xml=ElementTree.fromstring(doc.read('word/document.xml'))
            return '\n'.join(''.join(t.text or '' for t in p.iterfind('.//{*}t')) for p in xml.iterfind('.//{*}p'))
    return raw.decode('utf-8-sig',errors='replace')

def run(route,d):
    role=d.get('role','Full-Stack Developer')
    lang=d.get('language','en')
    if route=='analyze':
        text=d.get('resume_text','')
        if d.get('resume_file'): text=extract(d['resume_file'],bytes(upload.to_py()))
        if len(text.strip())<20: raise ValueError()
        return analyze_resume(text[:100000],role,lang)
    if route=='compare':
        result=analyze_resume(d['after_text'],role,lang)
        return dict(before=d['before_score'],after=result['ats_score'],delta=result['ats_score']-d['before_score'],after_analysis=result)
    if route=='evidence': return compare_skill_evidence(role,d['resume_text'],d['job_text'])
    if route=='roadmap': return generate_roadmap(role,d['missing_skills'],d['hours_per_day'],d['weeks'],lang)
    if route=='quiz': return dict(questions=build_quiz(skills=d.get('skills') or ROLE_SKILLS[role]['core'],limit=d.get('limit',8)))
    if route=='chat': return generate_chat_reply(d['message'],lang,d.get('context'))
    raise ValueError()
