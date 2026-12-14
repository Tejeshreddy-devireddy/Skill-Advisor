"""Build a public preview without protected pages, API clients or account data."""
from pathlib import Path
import shutil
import sys

from app import create_app

out = Path(sys.argv[1])
out.mkdir(parents=True, exist_ok=False)
html = create_app().test_client().get("/").get_data(as_text=True)
source = "https://github.com/Tejeshreddy-devireddy/Skill-Advisor#quick-start"
html = (html.replace('href="/"', 'href="./"').replace('"/static/', '"static/')
        .replace('href="/signup"', 'href="' + source + '"')
        .replace('href="/login">Sign in', 'href="dashboard.png">Preview')
        .replace('Get started', 'Run locally')
        .replace('8 CAREER PATHS · 6 LANGUAGES', 'PUBLIC PREVIEW · 6 LANGUAGES')
        .replace('Match your résumé to a role, find skill gaps and build a weekly learning plan.',
                 'Explore the career tools below. Sign-in and personal progress are available in the locally installed app.'))
assert 'href="/' not in html and '<form' not in html
(out/'index.html').write_text(html)
(out/'.nojekyll').touch()
shutil.copy('docs/dashboard.png', out)
for name in ['dashboard.html', 'workspace.html']:
    (out/name).write_text('<!doctype html><meta charset="utf-8"><meta http-equiv="refresh" content="0;url=./"><title>SkillAdvisor</title><a href="./">View the public preview</a>')
for folder in ['css','images','fonts']:
    shutil.copytree('static/'+folder, out/'static'/folder)
(out/'static/js').mkdir()
for name in ['site.js','motion.js']:
    shutil.copy('static/js/'+name, out/'static/js')
css = out/'static/css/landing.css'
css.write_text(css.read_text().replace('/static/images/', '../images/'))
