#!/usr/bin/env python3
"""Minimal TikZ flyer: per university two horizontal bars - permanent staff (all groups) and permanent
teaching & research staff. Data: ../staff_headcounts/permanent_staff.csv (IFG replies + estimates)."""
import csv, os, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
rows = list(csv.DictReader(open(os.path.join(HERE, 'permanent_staff.csv'))))
SHORT = {'univie': 'Uni Wien', 'unigraz': 'Uni Graz', 'uibk': 'Uni Innsbruck', 'meduniwien': 'MedUni Wien',
         'medunigraz': 'MedUni Graz', 'i-med': 'MedUni Innsbruck', 'plus': 'Uni Salzburg', 'tuwien': 'TU Wien',
         'tugraz': 'TU Graz', 'unileoben': 'Montanuni Leoben', 'boku': 'BOKU Wien', 'vetmed': 'Vetmeduni Wien',
         'wu': 'WU Wien', 'jku': 'JKU Linz', 'aau': 'Uni Klagenfurt', 'dieangewandte': 'Angewandte Wien',
         'mdw': 'mdw Wien', 'moz': 'Mozarteum Salzburg', 'kug': 'KUG Graz', 'kunstuni-linz': 'Kunstuni Linz',
         'akbild': 'Akademie d. bild. K\\"unste', 'donau-uni': 'Uni f. Weiterbildung Krems'}
data = []
for r in rows:
    tot, sci = int(float(r['perm_total_hc'])), int(float(r['perm_scientific_hc']))
    data.append((SHORT[r['key']], tot, sci, r['perm_status'].startswith('IFG')))
data.sort(key=lambda d: -d[1])
xmax = max(d[1] for d in data)
scale = 11.0 / xmax          # cm per head
rowh = 0.95
lines = []
for i, (name, tot, sci, ifg) in enumerate(data):
    y = -i * rowh
    flag = '' if ifg else '$^{\\ast}$'
    lines.append(f"\\node[anchor=east,font=\\small] at (-0.15,{y-0.2:.2f}) {{{name}{flag}}};")
    lines.append(f"\\fill[barall] (0,{y:.2f}) rectangle ({tot*scale:.3f},{y-0.34:.2f});")
    lines.append(f"\\node[anchor=west,font=\\scriptsize] at ({tot*scale:.3f},{y-0.17:.2f}) {{{f'{tot:,}'.replace(',', chr(92)+',')}}};")
    lines.append(f"\\fill[barsci] (0,{y-0.4:.2f}) rectangle ({sci*scale:.3f},{y-0.74:.2f});")
    lines.append(f"\\node[anchor=west,font=\\scriptsize] at ({sci*scale:.3f},{y-0.57:.2f}) {{{f'{sci:,}'.replace(',', chr(92)+',')}}};")
ymin = -len(data) * rowh
tex = r"""\documentclass[a4paper]{article}
\usepackage[margin=1.2cm]{geometry}
\usepackage[T1]{fontenc}\usepackage[utf8]{inputenc}\usepackage{lmodern}
\usepackage{tikz}
\pagestyle{empty}
\definecolor{barall}{RGB}{160,160,160}
\definecolor{barsci}{RGB}{0,90,160}
\begin{document}
\begin{center}
{\LARGE\bfseries Unbefristet besch\"aftigt an \"Osterreichs 22 \"offentlichen Universit\"aten}\\[2pt]
{\small K\"opfe, Stichtag 31.\,12.\,2025 \quad
\tikz\fill[barall] (0,0) rectangle (0.35,0.2); alle Besch\"aftigten \quad
\tikz\fill[barsci] (0,0) rectangle (0.35,0.2); wissenschaftliches/k\"unstlerisches Personal}
\end{center}
\vspace{2mm}
\begin{center}
\begin{tikzpicture}[x=1cm,y=1cm]
""" + "\n".join(lines) + f"""
\\draw[gray!60,thin] (0,0.2) -- (0,{ymin:.2f});
\\end{{tikzpicture}}
\\end{{center}}
\\vfill
{{\\footnotesize\\noindent
Wissenschaftliches Personal: Antworten der Universit\\"aten auf das IFG-Begehren vom 27.\\,11.\\,2026 (UHSBV Anlage 9:
unbefristete Univ.-Prof., assoz./ao. Prof., \\"ubriges wiss./k\\"unstl. Personal ohne Lektor:innen, Drittmittel, \\"Arzt:innen in
Facharztausbildung, Studierende; WU: 1.\\,10.\\,2025). $^{{\\ast}}$~keine Antwort: Sch\\"atzung aus unidata-K\\"opfen 2025 $\\times$
Unbefristet-Anteil 2019 (1744/AB). Allgemeines Personal (Verwaltung, Technik, Bibliothek) ist bei allen Universit\\"aten
gesch\\"atzt, weil keine Universit\\"at und kein Ministerium den Unbefristet-Anteil ver\\"offentlicht. Keine Universit\\"at konnte
sagen, wie viele der unbefristet Besch\\"aftigten eine Pflicht-Lehrveranstaltung halten -- au\\ss er dem Mozarteum (276 von 293).
Quellen und Rechenweg: github.com/alexjungaalto/austria-core-teaching.}}
\\end{{document}}
"""
open(os.path.join(HERE, 'flyer.tex'), 'w').write(tex)
r = subprocess.run(['pdflatex', '-interaction=nonstopmode', 'flyer.tex'], cwd=HERE, capture_output=True, text=True)
print('pdflatex rc', r.returncode, [l for l in r.stdout.splitlines() if l.startswith('!')][:5])
