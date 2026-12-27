#!/usr/bin/env python3
"""Three bars per university (final universities only): permanent staff all groups, permanent teaching & research
staff, permanent staff who are sole teacher in charge of >=1 core BSc/MSc course. Data: ../headline.csv +
../staff_headcounts/permanent_staff.csv."""
import csv, os, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
FINAL = "univie unigraz uibk jku meduniwien medunigraz i-med plus tuwien tugraz aau wu boku dieangewandte unileoben kunstuni-linz vetmed akbild donau-uni mdw kug".split()
SHORT = {'univie': 'Uni Wien', 'unigraz': 'Uni Graz', 'uibk': 'Uni Innsbruck', 'meduniwien': 'MedUni Wien',
         'medunigraz': 'MedUni Graz', 'i-med': 'MedUni Innsbruck', 'plus': 'Uni Salzburg', 'tuwien': 'TU Wien',
         'tugraz': 'TU Graz', 'unileoben': 'Montanuni Leoben', 'boku': 'BOKU Wien', 'vetmed': 'Vetmeduni Wien',
         'wu': 'WU Wien', 'jku': 'JKU Linz', 'aau': 'Uni Klagenfurt', 'dieangewandte': 'Angewandte Wien',
         'mdw': 'mdw Wien', 'moz': 'Mozarteum Salzburg', 'kug': 'KUG Graz', 'kunstuni-linz': 'Kunstuni Linz',
         'akbild': 'Akademie d. bild. K\\"unste', 'donau-uni': 'Uni f. Weiterbildung Krems'}
perm = {r['key']: r for r in csv.DictReader(open(os.path.join(HERE, 'permanent_staff.csv')))}
head = {r['key']: r for r in csv.DictReader(open(os.path.join(HERE, 'headline.csv')))}
data = []
for k in FINAL:
    p, h = perm[k], head[k]
    data.append((SHORT[k], int(float(p['perm_total_hc'])), int(float(p['perm_scientific_hc'])),
                 int(h['n_core_permanent']), p['perm_status'].startswith('IFG')))
data.sort(key=lambda d: -d[1])
xmax = max(d[1] for d in data); scale = 10.0 / xmax
rowh = 0.98; bh = 0.26
def num(n): return f'{n:,}'.replace(',', '\\,')
L = []
for i, (name, tot, sci, core, ifg) in enumerate(data):
    y = -i * rowh; flag = '' if ifg else '$^{\\ast}$'
    L.append(f"\\node[anchor=east,font=\\small] at (-0.15,{y-0.55:.2f}) {{{name}{flag}}};")
    for j, (val, col) in enumerate(((tot, 'barall'), (sci, 'barsci'), (core, 'barcore'))):
        y0 = y - j * (bh + 0.04)
        L.append(f"\\fill[{col}] (0,{y0:.2f}) rectangle ({val*scale:.3f},{y0-bh:.2f});")
        L.append(f"\\node[anchor=west,font=\\scriptsize] at ({val*scale:.3f},{y0-bh/2:.2f}) {{{num(val)}}};")
ymin = -len(data) * rowh
T = sum(d[1] for d in data); S = sum(d[2] for d in data); C = sum(d[3] for d in data)
tex = r"""\documentclass[a4paper]{article}
\usepackage[margin=0.9cm]{geometry}
\usepackage[T1]{fontenc}\usepackage[utf8]{inputenc}\usepackage{lmodern}
\usepackage{tikz}
\pagestyle{empty}
\definecolor{barall}{RGB}{175,175,175}
\definecolor{barsci}{RGB}{0,90,160}
\definecolor{barcore}{RGB}{200,40,30}
\begin{document}
\begin{center}
{\LARGE\bfseries Wer h\"alt die Pflichtvorlesungen?}\\[3pt]
{\small 21 \"offentliche Universit\"aten, K\"opfe 31.\,12.\,2025 bzw. Studienjahre 2025/26--2026/27}\\[4pt]
{\small
\tikz\fill[barall] (0,0) rectangle (0.35,0.2); unbefristet besch\"aftigt, alle\quad
\tikz\fill[barsci] (0,0) rectangle (0.35,0.2); davon wissenschaftlich/k\"unstlerisch\quad
\tikz\fill[barcore] (0,0) rectangle (0.35,0.2); davon alleinige Leitung einer Pflicht-LV (BSc/MSc)}
\end{center}
\begin{center}
\begin{tikzpicture}[x=1cm,y=1cm]
""" + "\n".join(L) + f"""
\\draw[gray!60,thin] (0,0.2) -- (0,{ymin:.2f});
\\end{{tikzpicture}}
\\end{{center}}
\\vfill
{{\\footnotesize\\noindent
\\textbf{{Summe der 21 Universit\\"aten:}} {num(T)} unbefristet Besch\\"aftigte, davon {num(S)} wissenschaftlich/k\\"unstlerisch,
davon {num(C)} alleinige Leiter:innen mindestens einer Pflicht- oder Wahlpflicht-Lehrveranstaltung eines Bachelor- oder
Masterstudiums ({100*C/S:.0f}\\,\\% des wissenschaftlichen, {100*C/T:.0f}\\,\\% des gesamten unbefristeten Personals).
Rot: aus den \\"offentlichen Lehrveranstaltungsverzeichnissen (CAMPUSonline, TISS, KUSSS, eVVZ, base) der Semester 2025W, 2026S, 2026W
gez\\"ahlt; Seminare, Abschlussarbeiten, Exkursionen und Praktika ausgenommen; LVs mit mehr als einer Leitung z\\"ahlen f\\"ur
niemanden; Unbefristung nach Titel (Univ.-Prof., Assoz./ao. Prof., Senior Lecturer/Scientist/Artist) -- also eine Untergrenze bei
Personen ohne sichtbaren Titel und eine Obergrenze bei befristeten Professuren nach \\S\\,99 Abs.\\,1 UG.
Blau: IFG-Antworten der Universit\\"aten vom 21.--23.\\,12.\\,2026 (UHSBV Anlage 9), $^{{\\ast}}$~keine Antwort, gesch\\"atzt.
Grau: blau plus gesch\\"atztes allgemeines Personal (unidata 2025 $\\times$ Unbefristet-Anteil 2019) -- niemand ver\\"offentlicht diese Zahl.
Noch offen: Mozarteum (Uni Wien: nur 2026S und 2026W erfasst). Medizinische Universit\\"aten: nur BSc/MSc gez\\"ahlt (Diplomstudium Humanmedizin ausgenommen), Blocklehre mit vielen Lehrenden z\\"ahlt f\\"ur niemanden.}}
\\end{{document}}
"""
open(os.path.join(HERE, 'chart.tex'), 'w').write(tex)
r = subprocess.run(['pdflatex', '-interaction=nonstopmode', 'chart.tex'], cwd=HERE, capture_output=True, text=True)
print('pdflatex rc', r.returncode, [l for l in r.stdout.splitlines() if l.startswith('!')][:5])
print('totals', T, S, C, f'{100*C/S:.0f}% {100*C/T:.0f}%')
