"""Build from Markdown using Python Markdown and Playwright with installed Chrome."""
from pathlib import Path
import re
import sys
import markdown
from playwright.sync_api import sync_playwright

if sys.argv[1:] == ["two-over-one"]:
    folder, label, guide_name, card_name = "two-over-one", "2/1 GF", "two-over-one", "two-over-one-card"
    chapters = "index principles support minors reverse majors haxan continuations checkback nt twos competition two-suiters against-preempts defence slam".split()
elif not sys.argv[1:]:
    folder, label, guide_name, card_name = "light", "Polish Club Light", "polish-club-light", "light-card"
    chapters = "index principles support club suits nt twos competition two-suiters against-preempts defence drury preempts slam differences".split()
else:
    raise SystemExit("Usage: print_light.py [two-over-one]")
root = Path(__file__).resolve().parents[1] / "docs" / folder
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
def expand_details(text, keep_titles):
    lines = []
    inside = False
    for line in text.splitlines(keepends=True):
        title = re.fullmatch(r'\?\?\? note "(.+)"', line.rstrip("\n"))
        if title:
            inside = True
            if keep_titles:
                lines.append(f"### {title[1]}\n")
            continue
        if inside and line.strip():
            if line.startswith("    "):
                line = line[4:]
            else:
                inside = False
        lines.append(line)
    return "".join(lines)


def prepare(text):
    text = text.replace("# Light · ", "# ", 1).replace("# 2/1 GF · ", "# ", 1)
    text = re.sub(r"^\[(?:Polish Club Light|2/1 GF)\].*|^\[Download the A4.*", "", text, flags=re.M)
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
    html = markdown.markdown(text, extensions=["tables"])
    return re.sub("([♥♦])", r"<span class=red>\1</span>", html)

with sync_playwright() as pw:
    browser = pw.chromium.launch(channel="chrome")
    page = browser.new_page()
    page_breaks = {
        "slam": [("Which suit counts for 4NT?", "Keycards and follow-ups"), ("Late keycard ask", "Five notrump and follow-ups")],
        "index": [("Choosing between openings", "Opening decisions")],
        "nt": [("When responder offers 3NT after a transfer", "Notrump continuations")],
        "twos": [("With five in one major and four in the other", "Precision 2♣ continuations"), ("Multi 2♦", "Multi and game decisions"), ("Weak 2♥ and 2♠", "Weak major openings")],
        "club": [("After 1♦, allow for zero", "The negative diamond response"), ("After a positive major", "1♣ and a positive major")],
        "defence": [("Sandwich 1NT", "After both opponents bid"), ("Weak raises over their 1NT", "Competitive raises"), ("Reopening after a suit opening and two passes", "Reopening and balancing"), ("Direct spade overcalls over a weak 2♥", "Spades over weak hearts"), ("After partner overcalls a weak 2♥ with 2♠", "After the simple overcall"), ("Slam after a spade overcall", "Control questions"), ("Balancing after a natural preempt", "A long major after two passes"), ("Balancing after 1M–2M", "When they bid and raise"), ("Balancing after they rebid hearts", "Balancing with spades")],
        "suits": [("1♥ and 1♠ responses", "Major openings"), ("1M–2M · game decision", "After a major raise")],
        "competition": [("After they intervene over 1M", "Doubles and overcalls"),
                        ("Is double an invitation?", "Competitive invitations and 1♦"), ("When to compete to three", "Competitive decisions")],
    } if folder == "light" else {
        "slam": [("Is 4NT a keycard ask?", "Keycards and follow-ups"), ("Late keycard ask", "Five notrump and follow-ups")],
        "minors": [("After 1♣–1M–2M", "Opener raises our major")],
        "defence": [("Sandwich 1NT", "After both opponents bid"), ("Advancing a natural overcall", "Supporting an overcall"), ("Weak raises over their 1NT", "Competitive raises"), ("Strength double", "Takeout and strength doubles"), ("Direct spade overcalls over a weak 2♥", "Spades over weak hearts"), ("After partner overcalls a weak 2♥ with 2♠", "After the simple overcall"), ("Slam after a spade overcall", "Control questions"), ("Balancing after a natural preempt", "A long major after two passes"), ("Balancing after 1M–2M", "When they bid and raise"), ("Balancing after they rebid hearts", "Balancing with spades")],
        "competition": [("Our major followed by a natural overcall", "Competitive responses"),
                        ("They double a suit opening", "Responding after a double")],
    }
    page_breaks["against-preempts"] = [("Doubles and Lebensohl", "Over a natural weak two"), ("Three- and four-level openings", "Higher preempts")]
    page_breaks["defence"].insert(0, ("Two-suited jumps over a natural minor", "Major and minor overcalls"))
    guide = []
    for chapter in chapters:
        section = (root / (chapter + ".md")).read_text()
        # Only the preempt chapter uses disclosure labels as print headings.
        section = expand_details(section, chapter == "against-preempts")
        section = section.replace("[Defence against preempts](against-preempts.md)\n\n", "")
        for heading, title in page_breaks.get(chapter, []):
            before, after = section.split("## " + heading + "\n")
            guide.append(before)
            section = f"# {title}\n\n## {heading}\n{after}"
        guide.append(section)
    quick = ["# "+x for x in (root/"quick.md").read_text().split("\n## ")[1:]]
    for name, sections in [(guide_name,guide), (card_name,quick)]:
        body = ""
        for i, section in enumerate(sections,1):
            body += f"<article><header><span>{label.upper()}</span><span>TRIAL EDITION 1</span></header><main>{prepare(section)}</main><footer><span>POLISH CLUB NOTES</span><span>{i:02} / {len(sections):02}</span></footer></article>"
        card_css = "p,ol,ul,table{margin:.33em 0} td,th{padding:.19em .45em} h3{margin:.62em 0 .26em} h1{font-size:1.75em} td:first-child{min-width:0}" if name == card_name else ""
        if name == card_name:
            card_css += "article:last-child{padding:10mm 10mm} article:last-child footer{left:12mm;right:12mm} article:last-child main{line-height:1.19} article:last-child p{margin:.26em 0}"
            card_css += "article:last-child td{padding:.04em .35em}"
        page.set_content(f"<meta charset=utf-8><title>{label}</title><style>{css}{card_css}</style>{body}")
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
