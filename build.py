"""Builds the MyFamily website: fills src/pages with settings.json and writes site/."""
import json, re, shutil, pathlib

ROOT = pathlib.Path(__file__).parent
SRC, OUT = ROOT / "src", ROOT / "docs"
settings = json.loads((ROOT / "settings.json").read_text())

NAV = [("index.html", "Home"), ("privacy.html", "Privacy"),
       ("support.html", "Support"), ("delete-account.html", "Delete account")]

def fill(text):
    def sub(m):
        key = m.group(1)
        val = settings.get(key, "").strip()
        return val if val else f'<mark>[{key}]</mark>'
    text = re.sub(r'mailto:\{\{EMAIL\}\}', 'mailto:' + settings.get("EMAIL", ""), text)
    return re.sub(r'\{\{(\w+)\}\}', sub, text)

def page(name, body):
    title = re.search(r'<!-- title: (.*?) -->', body).group(1)
    body = re.sub(r'<!-- title: .*? -->\n?', '', body)
    nav = "".join(
        f'<a href="{href}"{" aria-current=\"page\"" if href == name else ""}>{label}</a>'
        for href, label in NAV)
    foot = "".join(f'<a href="{href}">{label}</a>' for href, label in NAV[1:])
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="MyFamily is a private space for your family to plan events, share activities, chat, keep recipes and save memories.">
<meta name="theme-color" content="#719477">
<link rel="icon" href="favicon.png">
<link rel="apple-touch-icon" href="apple-touch-icon.png">
<link rel="stylesheet" href="style.css">
</head>
<body>
<header class="site"><div class="wrap">
<a class="brand" href="index.html"><img src="apple-touch-icon.png" alt="">MyFamily</a>
<nav>{nav}</nav>
</div></header>
<main><div class="wrap">
{fill(body).strip()}
</div></main>
<footer class="site"><div class="wrap">
<p>{foot}</p>
<p>&copy; 2026 {fill("{{NAME}}")}</p>
</div></footer>
</body>
</html>
'''

if OUT.exists():
    shutil.rmtree(OUT)
OUT.mkdir()
for f in SRC.iterdir():
    if f.is_file():
        shutil.copy(f, OUT / f.name)
for f in (SRC / "pages").glob("*.html"):
    (OUT / f.name).write_text(page(f.name, f.read_text()))
(OUT / ".nojekyll").touch()
missing = [k for k, v in settings.items() if not v.strip()]
print("Built", OUT, "| still blank:", ", ".join(missing) or "none")
