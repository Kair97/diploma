"""Builds the thesis: thesis/output/Thesis.docx, Thesis.tex and references.bib.

Usage (from the Diploma folder):   python thesis/build.py
Requires results/summary.json and results/figures/ (run experiments/analyze.py and make_diagrams.py first).
"""
import json
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import content_a
import content_b
import content_d
import engine
import refs

try:
    import content_c
except ImportError:  # chapter 3 not written yet
    content_c = None


def main():
    res = os.environ.get("SP_RESULTS", os.path.join(ROOT, "results"))
    with open(os.path.join(res, "summary.json")) as f:
        S = json.load(f)
    blocks = content_a.front_matter() + content_a.introduction() + content_a.chapter1() + content_b.chapter2(S)
    if content_c:
        blocks += content_c.chapter3(S) + content_d.conclusion(S) + [content_a.H1s("References"), ("refs",)] + content_d.appendices(S)
        abstract = content_d.abstract_results(S)
    else:
        blocks += [content_a.H1s("References"), ("refs",)]
        abstract = content_a.P("[results]")
    blocks = [abstract if b == "ABSTRACT_RESULTS" else b for b in blocks]
    out = os.environ.get("SP_THESIS_OUT", os.path.join(HERE, "output"))
    os.makedirs(os.path.join(out, "figures"), exist_ok=True)
    fig_dir = os.path.join(res, "figures")
    for name in os.listdir(fig_dir):
        shutil.copy(os.path.join(fig_dir, name), os.path.join(out, "figures", name))
    r = engine.DocxRenderer(blocks, fig_dir)
    r.render(os.path.join(out, "Thesis.docx"))
    engine.LatexRenderer(blocks).render(os.path.join(out, "Thesis.tex"))
    with open(os.path.join(out, "references.bib"), "w", encoding="utf-8") as f:
        f.write(refs.bibtex())
    cited = r.num.cites
    online = [k for k in cited if refs.REFS[k]["kind"] in ("misc", "techreport")]
    print(f"references cited: {len(cited)} of {len(refs.REFS)} in the database; RFCs/preprints/reports: {len(online)}")
    print("not cited:", sorted(set(refs.REFS) - set(cited)))
    words = 0
    for b in blocks:
        if len(b) > 1 and isinstance(b[1], dict):
            words += len(b[1].get("text", "").split()) + sum(len(i.split()) for i in b[1].get("items", []))
    print("words in running text:", words)


if __name__ == "__main__":
    main()
