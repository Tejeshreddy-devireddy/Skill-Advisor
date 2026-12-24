"""Build the public landing page. Run python deploy/pages.py NEW_DIRECTORY."""
import shutil
import sys
from pathlib import Path

from jinja2 import Environment, FileSystemLoader

root = Path(__file__).resolve().parents[1]
out = Path(sys.argv[1])
out.mkdir(parents=True, exist_ok=False)
(out / ".nojekyll").touch()
env = Environment(loader=FileSystemLoader(root / "templates"), autoescape=True)
env.globals["url_for"] = lambda endpoint, filename: "/static/" + filename
html = env.get_template("landing.html").render(
    g={"user": None}, request={"path": "/"},
)
html = html.replace('/static/', './static/').replace('href="/"', 'href="./"')
for target in ("login", "signup"):
    html = html.replace(f'href="/{target}"', f'href="./{target}.html"')
html = html.replace("</body>", (root / "deploy/welcome.html").read_text() + "</body>")
(out / "index.html").write_text(html)
for target in ("login", "signup", "workspace", "dashboard"):
    (out / f"{target}.html").write_text(html)

assets = out / "static"
for folder in ("fonts", "images"):
    shutil.copytree(root / "static" / folder, assets / folder)
for name in ("fonts", "style", "site", "landing", "motion", "transitions"):
    path = Path(f"css/{name}.css")
    (assets / path).parent.mkdir(exist_ok=True)
    (assets / path).write_text((root / "static" / path).read_text().replace("/static/", "../"))
(assets / "js").mkdir()
for name in ("site", "motion"):
    shutil.copyfile(root / f"static/js/{name}.js", assets / f"js/{name}.js")
shutil.copyfile(root / "deploy/welcome.js", assets / "js/welcome.js")
