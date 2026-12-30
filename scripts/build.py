#!/usr/bin/env python3
"""Build a GitHub Pages site using Python standard library only."""
from html import escape
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
TEMPLATE = ROOT / 'site' / 'template.html'
OUTPUT = ROOT / 'index.html'

PV = '<script data-aw="pv-v1">\n(() => {\n if (location.origin!==\'https://aipmandy.github.io\' || top!==self || window.__awVisible || navigator.doNotTrack===\'1\' || navigator.globalPrivacyControl || navigator.webdriver) return;\n const path=\'/intj-high-salary-guide/\';\n if (path===\'/\' ? ![\'/\',\'/index.html\'].includes(location.pathname) : !location.pathname.startsWith(path)) return;\n window.__awVisible=true;\n let sent=false;\n function show(){\n  if(sent || document.visibilityState!==\'visible\' || document.prerendering)return;\n  requestAnimationFrame(()=>requestAnimationFrame(()=>{\n   if(sent || document.visibilityState!==\'visible\' || document.prerendering)return;\n   sent=true;\n   document.removeEventListener(\'visibilitychange\',show);\n   fetch(\'https://metaver.vip/api/analytics/collect\',{method:\'POST\',credentials:\'omit\',referrerPolicy:\'no-referrer\',keepalive:true,body:JSON.stringify({type:\'PAGE_VIEW\',path,target:\'pages:visible-v1\'})}).catch(()=>{});\n  }));\n }\n document.addEventListener(\'visibilitychange\',show);\n show();\n})();\n</script>'

def chapter_html(c):
    """Give the historical chapter links real targets even before scripts run."""
    steps = ''.join('<li>' + escape(text) + '</li>' for text in c['actions'])
    return (
        f'<details class="chapter" id="chapter-{escape(c["id"])}">'
        f'<summary><span class="chapter-id">{escape(c["id"])}</span>'
        f'<div><div class="chapter-title">{escape(c["title"])}</div>'
        f'<p class="chapter-sub">{escape(c["lead"])}</p></div>'
        '<span class="chapter-arrow" aria-hidden="true">+</span></summary>'
        f'<div class="chapter-content"><div class="chapter-hint">{escape(c["stage"])} · {escape(c["duration"])}</div>'
        f'<h4>照着这{len(c["actions"])}步做</h4><ol>{steps}</ol>'
        f'<h4>具体示例</h4><div class="example">{escape(c["example"])}</div>'
        f'<h4>别踩这个坑</h4><p class="danger">{escape(c["pitfall"])}</p>'
        f'<p class="deliver">本章交付：{escape(c["deliverable"])}</p></div></details>'
    )


def generate():
    text = TEMPLATE.read_text(encoding='utf-8')
    text = text.replace('<meta name="robots" content="noindex,follow" data-template-only>\n', '', 1)
    for kind in ('chapters', 'templates', 'plan'):
        content = json.loads((ROOT / 'data' / f'{kind}.json').read_text(encoding='utf-8'))
        if kind == 'chapters':
            entries = '\n'.join(chapter_html(c) for c in content)
            text = text.replace('<!-- chapter entries -->', entries)
        # Prevent accidentally forming a closing script tag in embedded JSON.
        encoded = json.dumps(content, ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c')
        text = text.replace(f'__{kind.upper()}_JSON__', encoded)
    return text.replace('</body>', PV + '\n</body>', 1)

def main():
    output = generate()
    if '--check' in sys.argv:
        if not OUTPUT.exists() or OUTPUT.read_text(encoding='utf-8') != output:
            print('index.html is stale: run python3 scripts/build.py', file=sys.stderr)
            sys.exit(1)
        print('index.html is up to date')
        return
    OUTPUT.write_text(output, encoding='utf-8')
    print('Generated', OUTPUT)

if __name__ == '__main__':
    main()
