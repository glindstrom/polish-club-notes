"""Build from Markdown using Python Markdown and Playwright with installed Chrome."""
from pathlib import Path
import re
import markdown
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[1] / "docs" / "light"
chapters = "index principles club suits nt twos competition defence preempts slam differences".split()
css = """
@page {size:A4; margin:0}
* {box-sizing:border-box}
body {margin:0;color:#192941;font:11.5pt/1.36 Arial,sans-serif}
article {width:210mm;height:296.8mm;break-after:page;padding:15mm 17mm;position:relative}
article:last-child {break-after:auto}
header,footer {display:flex;justify-content:space-between;font-size:9pt;letter-spacing:1.2px;font-weight:bold;color:#14675f}
header {border-bottom:2pt solid #14675f;padding-bottom:3mm}
footer {position:absolute;bottom:11mm;left:17mm;right:17mm;border-top:1px solid #aac3bf;padding-top:2mm}
h1 {font: bold 2.15em/1.1 Georgia;margin:.53em 0;color:#183252}
h2,h3 {font-size:1.25em;margin:1em 0 .35em;color:#10665e}
p,ol,ul {margin:.55em 0}
li {margin:.35em 0}
table {border-collapse:collapse;width:100%;font-size:.96em;margin:.75em 0}
td,th {padding:.38em .6em;border-bottom:1px solid #cfdddf;text-align:left;vertical-align:top}
th {background:#203c59;color:white}
tr:nth-child(even) {background:#eef5f5}
td:first-child {font-weight:bold;min-width:30mm}
.red {color:#b3303f} th .red {color:#ffcbcb}
"""
def prepare(text):
    text = text.replace("# Light · ", "# ", 1)
    text = re.sub(r"^\[Polish Club Light\].*|^\[Download the A4.*", "", text, flags=re.M)
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
    html = markdown.markdown(text, extensions=["tables"])
    return re.sub("([♥♦])", r"<span class=red>\1</span>", html)

with sync_playwright() as pw:
    browser = pw.chromium.launch(channel="chrome")
    page = browser.new_page()
    guide = [(root / (k+".md")).read_text() for k in chapters]
    quick = ["# "+x for x in (root/"quick.md").read_text().split("\n## ")[1:]]
    for name, sections in [("polish-club-light",guide), ("light-card",quick)]:
        body = ""
        for i, section in enumerate(sections,1):
            body += f"<article><header><span>POLISH CLUB LIGHT</span><span>TRIAL EDITION 1</span></header><main>{prepare(section)}</main><footer><span>POLISH CLUB NOTES</span><span>{i:02} / {len(sections):02}</span></footer></article>"
        page.set_content(f"<meta charset=utf-8><title>Polish Club Light</title><style>{css}</style>{body}")
        sizes = page.locator("article").evaluate_all("""els=>els.map(el=>{
            const main=el.querySelector("main"),foot=el.querySelector("footer");
            for(let s=12;s>=9;s-=.1){
                main.style.fontSize=s+"pt";
                if(main.getBoundingClientRect().bottom+18<foot.getBoundingClientRect().top && main.scrollWidth<=main.clientWidth+1)return s.toFixed(1);
            }
            throw Error("Page overflow "+main.innerText.slice(0,40))
        })""")
        print(name,sizes)
        page.pdf(path=str(root/(name+".pdf")),prefer_css_page_size=True,print_background=True)
    browser.close()
