"""Forward the original Pages links to the hosted Flask app."""
from pathlib import Path
import sys

host = "https://skill-advisor-2cz5.onrender.com"
out = Path(sys.argv[1])
out.mkdir(parents=True, exist_ok=False)
(out / ".nojekyll").touch()
for name, route in (("index", "/"), ("dashboard", "/dashboard"), ("workspace", "/workspace")):
    url = host + route
    (out / f"{name}.html").write_text(f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Opening SkillAdvisor</title>
<script>location.replace("{url}" + location.hash)</script>
<noscript><meta http-equiv="refresh" content="0;url={url}"></noscript>
</head><body><a href="{url}">Open SkillAdvisor</a></body></html>
""")
