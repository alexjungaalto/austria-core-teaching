# Who teaches the core courses? Austrian public universities, 2025/26 – 2026/27

Public documentation for a count made on 27 December 2026: for each of the 22 public universities under
§ 6 Universitätsgesetz 2002, how many permanently employed staff members are the **sole teacher in charge of at least one
core course** (Pflichtfach or Wahlpflichtfach / gebundenes Wahlfach) of a Bachelor or Master programme, compared with the
university's total permanent headcount.

**This repository contains no personal data.** It lists the public websites and endpoints that were used
(`SOURCES.md`), the counting rules (`METHOD.md`), the aggregated results per university (`headline.csv`,
`permanent_staff.csv`) and the charts (`chart.pdf`, `flyer.pdf`). The per-course and per-person tables from which the
counts were made are not published; every number can be reproduced from the sources listed.

## The question

The universities were asked under the Informationsfreiheitsgesetz (request of 27 November 2026) how many of their
permanently employed academics taught a compulsory core course in 2025/26. Sixteen answered with their permanent
scientific headcount (UHSBV Anlage 9, 31 December 2025) and declined the teaching count as "not available". One
university (Mozarteum Salzburg) answered the teaching question. This count shows that the number can be read from the
course directories every university publishes under § 76 Abs. 1 UG.

## Counting rules (short form, full text in METHOD.md)

- **Core course**: a Lehrveranstaltung that the curriculum tree of the campus system or the curriculum text marks as
  Pflichtfach/Pflichtmodul (`compulsory`) or as Wahlpflichtfach / gebundenes Wahlfach / Wahlmodul with a required minimum
  (`compulsory_elective`). Freie Wahlfächer, Erweiterungscurricula, Universitätslehrgänge, Doktorat, Lehramt and
  Diplomstudien are excluded from the headline.
- **Excluded course types**: seminars of every kind (SE, PS, PV, KO, Kolloquium, thesis seminars), theses, excursions,
  external internships, orientation-only courses.
- **Sole teacher in charge**: exactly one person in the in-charge role. Where the campus system shows no such role
  (most CAMPUSonline instances list all lecturers as "Vortragende"), a course counts only when exactly one lecturer is
  listed. Courses with two or more lecturers count for nobody.
- **Permanent**: classified by the job title shown in the university's public directory (Univ.-Prof., Assoz./ao. Prof.,
  Univ.-Doz., Senior Lecturer / Senior Scientist / Senior Artist, Universitätslehrer:in). Assistenzprofessor:innen
  (tenure track), Universitätsassistent:innen, project staff, Lektor:innen, visiting and honorary professors, emeriti
  and persons without a visible title are not counted.
- **Terms**: 2025W, 2026S and 2026W; a person counts if sole in charge in any of them.

## Results (all 22 universities, 27 December 2026)

| | heads |
|---|---:|
| permanently employed  all staff groups (general staff share estimated) | 24 680 |
| of which scientific/artistic staff (IFG replies; six universities estimated) | 9 533 |
| of which sole teacher in charge of ≥ 1 core Bachelor/Master course | 4 083 |

Per university in `headline.csv` and `chart.pdf`. Uni Wien covers 2026S and 2026W only; at the Mozarteum about 7 % of
course records could not be fetched (server timeouts), none of them single-lecturer courses. The three medical universities contribute almost nothing because the headline counts only Bachelor/Master
programmes (the Diplomstudium Humanmedizin is excluded) and their block teaching lists many lecturers per course.
Without them: 18 universities  7 581 permanent scientific staff  3 855 sole core teachers (51 %).

## How to read the numbers

- The teaching count is **title-based**. It is a lower bound where directories hide job titles (Salzburg, Klagenfurt,
  WU, JKU, mdw have hundreds of unresolved lecturers) and an upper bound where fixed-term professors under § 99 Abs. 1 UG
  carry the same title as permanent ones.
- The rule "two lecturers count for nobody" depresses universities that routinely list assistants next to the
  professor (BOKU, TU Wien, art universities).
- **No public source gives permanent headcounts per university.** The scientific part comes from the universities'
  own IFG replies; the general-staff part is an estimate (2025 headcounts from unidata.gv.at × the university's 2019
  permanent share from parliamentary reply 1744/AB). Details in `permanent_staff.csv` and `SOURCES.md`.
- The count says nothing about who does the actual teaching work inside a course.

## Reproduce

`python3 make_chart.py` and `python3 make_flyer.py` rebuild the PDFs from the two CSV files (pdflatex required).
The endpoints in `SOURCES.md` are public and need no login; be polite to the servers.

## Licence

CC BY 4.0 for the text and tables in this repository. The underlying course directories and staff pages belong to the
universities.
