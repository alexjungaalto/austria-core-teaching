# Austrian public universities: permanent staff who are sole teacher in charge of a core BSc/MSc course — research brief (27.12.2026)

Austrian twin of `../finland/BRIEF.md` (rule v3). Scope: the 22 public universities listed in § 6 Universitätsgesetz 2002
(keys as in `~/playground/linkedin/2026-11-27-unbefristet-lehre-ifg-at/universities.csv`):
univie, unigraz, uibk, meduniwien, medunigraz, i-med, plus, tuwien, tugraz, unileoben, boku, vetmed, wu, jku, aau,
dieangewandte, mdw, moz, kug, kunstuni-linz, akbild, donau-uni.

## Two numbers per university

1. **N_perm** = total headcount of employees with a PERMANENT (unbefristet) contract, ALL staff groups (scientific/artistic
   AND general/administrative staff), most recent reference date (ideally 31.12.2025, the Wissensbilanz / UHSBV Anlage 9 date).
   Collected centrally by ONE agent (`staff_headcounts/`) from unidata.gv.at (BMFWF data warehouse) and the universities'
   Wissensbilanzen / IFG replies. University agents do NOT need to collect this, but note any permanent-staff figure you stumble on.

2. **N_core** = number of DISTINCT permanently employed staff members who are the SOLE teacher in charge (LV-Leiter:in /
   LV-Leitung / "Leiter/in" / in CAMPUSonline the person listed as *Vortragende/r* with the leading role, in TISS the
   *LVA-Leitung*, in KUSSS the *LVA-Leiter/in* column, in u:find the first-listed lecturer / "Leitung") of at least one
   CORE course of a Bachelor or Master programme (ordentliches Bachelor-/Masterstudium) of that university, in academic year
   2025/26 (2025W + 2026S) or 2026/27 (2026W, where published). Any of these terms counts.
   - **Core course** = a Lehrveranstaltung that is listed in the curriculum (Curriculum / Studienplan, published in the
     Mitteilungsblatt and mirrored in the curriculum tree of the campus system) as **Pflichtfach / Pflichtmodul**
     ("compulsory") OR as **gebundenes Wahlfach / Wahlpflichtfach / Wahlmodul with a required minimum** ("compulsory
     elective" = choose-k-of-list). Report both with `compulsory_type` = `compulsory` | `compulsory_elective`; the headline
     uses BOTH together. **Freie Wahlfächer**, Erweiterungscurricula, Ergänzungsfächer chosen freely, Zusatzqualifikationen,
     Universitätslehrgänge (ULG), Doktorat, Lehramt (teacher-training BEd/MEd) and Diplomstudien (e.g. Humanmedizin,
     Rechtswissenschaften, Veterinärmedizin, Instrumentalstudium Diplom) do NOT count for the headline. Where a university's
     main programmes are Diplom/Lehramt (medical and some art universities), ALSO count them in a clearly separated
     secondary column (`level` = `Diplom` / `Lehramt`) so we can show the sensitivity — but keep the headline BSc + MSc only.
   - **Excluded even if compulsory**: every seminar-type course — LV types SE (Seminar), PS (Proseminar), PV (Privatissimum),
     KO (Konversatorium), Kolloquium, Forschungsseminar, Bachelorarbeit/Masterarbeit/Abschlussarbeit seminars, Journal Clubs,
     Lesekreise; also Bachelor-/Masterthesis entries themselves, Exkursionen (EX), external Praktika/Berufspraktika, and
     orientation-only entries (STEOP Orientierungs-LV without content, "Einführung in das Studium" when it is a 0.5-ECTS
     orientation). Lectures (VO), VU, UE, PR (lab), KS/KU/KV (Kurs), IK, AG, LU, Repetitorium, artistic one-to-one lessons
     (KE/KG/EU) etc. DO count.
   - **Sole teacher in charge**: exactly ONE person in the in-charge role. A course with 2+ persons in the in-charge role
     counts for NOBODY. If the campus system does not distinguish "in charge" from "mitwirkend", use: exactly one lecturer
     listed at all → that person; 2+ lecturers → nobody; and SAY SO in summary.md (`role_field_available` = yes/no).
     Where a course has several groups/parallel Lehrveranstaltungen (e.g. "UE Mathematik 1, Gruppe 3"), treat each LV
     (each LV number) separately.
   - **Permanently employed** is not published per person. Classify by the TITLE / Verwendung shown in the university's
     staff directory (CAMPUSonline Visitenkarte, TISS Adressbuch, u:find person page, jku.at team pages, university
     "Mitarbeiter:innen" pages, Pure/Research portals):

| category | titles | permanent? |
|---|---|---|
| `professor` | Univ.-Prof., O. Univ.-Prof., Universitätsprofessor:in (§ 98 / § 99 UG), Vertragsprofessor:in at art universities | yes (flag: § 99 Abs 1 fixed-term chairs are not distinguishable by title) |
| `assoc_prof` | Assoz. Prof., Assoziierte:r Professor:in, ao. Univ.-Prof., Ao. Univ.-Prof., Univ.-Doz., tit. ao. Univ.-Prof. holding a staff position | yes |
| `assist_prof_tt` | Assistenzprofessor:in, Ass.-Prof., Laufbahnstelle, "Tenure Track" | no (fixed-term until Qualifizierungsvereinbarung) |
| `senior_staff` | Senior Lecturer, Senior Scientist, Senior Artist, Universitätslehrer:in (art unis), Vertragsassistent:in / wiss. Mitarbeiter:in mit selbständiger Lehre WITHOUT "befristet"/"Projekt" marker, Bundeslehrer:in, Fachhochschul-style "Lehrende" on staff | yes (flag: Senior Lecturer/Scientist may be fixed-term; report count) |
| `univ_ass` | Universitätsassistent:in (prae-doc / post-doc), Projektassistent:in, Projektmitarbeiter:in, Doktorand:in, Research Assistant, Postdoc, Student:in | no |
| `external` | Lektor:in, externe:r Lehrbeauftragte:r, Gastprofessor:in, Honorarprofessor:in, Privatdozent:in only, Emeritus/Emerita, i.R., Ehrenprofessor | no |
| `clinical` | Facharzt/Fachärztin, Oberarzt, Assistenzarzt, Klinik staff with no academic title (medical universities) | unknown (report separately) |
| `non_academic_or_unknown` | administrative title or no title found anywhere | no (report count) |

## Deliverables — write into `/Users/junga1/playground/CoreTeaching/austria/<key>/`

- `core_courses.csv` — term,course_id,course_code,course_name,lv_type,ects,programme,level(BSc/MSc/Diplom/Lehramt),
  compulsory_type(compulsory|compulsory_elective),in_charge(names separated by ";"),n_in_charge,all_lecturers,source_url
  — one row per LV that is core in at least one BSc/MSc curriculum (list the programme(s) in `programme`, "|"-separated).
- `core_teachers.csv` — name,title_raw,unit,category,permanent(Y/N/unknown),n_sole_core_courses,n_sole_core_compulsory_only,
  example_course_code,example_course_name,example_programme,example_level,evidence_url — ONE row per distinct person who is
  the sole in-charge of ≥1 core BSc/MSc course (headline) — add rows for Diplom/Lehramt-only persons with
  `example_level` = Diplom/Lehramt and a column `headline(Y/N)`.
- `summary.md` — N_core (headline = permanent = Y persons, BSc+MSc, compulsory + compulsory_elective), N_core for
  compulsory-only, by category, the Diplom/Lehramt sensitivity, how many names unresolved, `role_field_available`,
  coverage (curricula scanned / curricula existing; faculties missing), terms covered, exact endpoints/URLs that worked,
  traps, and an honest statement whether N_core is complete or a lower bound.
- `log.md` — what you tried, status codes, what returned what, so the next person can resume.
- `raw/` — keep every download (JSON/HTML) in the folder; never delete.
- Any permanent-staff total you find for the university (Wissensbilanz, Personalbericht, IFG reply) → mention in summary.md
  with URL.

## Method hints

- **CAMPUSonline (CO) instances** — unigraz (online.uni-graz.at/kfu_online), tugraz (online.tugraz.at/tug_online),
  medunigraz (online.medunigraz.at/mug_online), kug (online.kug.ac.at/KUGonline), plus (online.plus.ac.at/plus_online),
  unileoben (online.unileoben.ac.at/mu_online), boku (online.boku.ac.at/BOKUonline), vetmed (online.vetmeduni.ac.at/vetmed_online? check),
  aau (campus.aau.at/cl ?), mdw (online.mdw.ac.at/mdw_online), moz (online.moz.ac.at/mozonline), kunstuni-linz
  (ufgonline.ufg.at/ufg_online), akbild (campus.akbild.ac.at/akbild_online), donau-uni (online.donau-uni.ac.at/uwk_online?),
  meduniwien (campus.meduniwien.ac.at/med.campus). Two generations:
  (a) **CO 3 SPA**: `…/ee/ui/ca2/app/desktop/#/slc.tm.cp/student/courses?$ctx=&$skip=0&objTermId=424&orgId=1`
  (this exact URL was sent by Uni Graz on 21.12.2026 as its § 76 UG course directory). The SPA calls REST endpoints under
  `…/ee/rest/slc.tm.cp/student/courses?...` (JSON; parameters like `$filter`, `$orderBy`, `$skip`, `$top`, `termId`, `orgId`),
  course detail `…/ee/rest/slc.tm.cp/student/courses/<id>`, lecturers/roles inside the detail or under `/lecturers`;
  curricula under `slc.tm.cp/student/degreeprograms`/`slc.cm.cp/...`/`slc.tm.cp/student/curriculum`. Discover with
  `curl -s -H 'Accept: application/json'`; look at the SPA's JS bundle for route names if needed (`grep -o 'slc\.[a-z.]*' bundle.js`).
  (b) **Legacy CO pages** (often still live): `…/wbLv.wbShowLVDetail?pStpSpNr=<id>` (course detail with
  "Vortragende/r (Mitwirkende/r)"), `…/wbLv.wbSearchLv?...`, `…/wbStpPortfolio.wbStpList` (all curricula),
  `…/wbStpCs.cbSpoTree?pStStudiumNr=&pStpStpNr=<id>&pStPersonNr=&pSJNr=<year>&pIsStudSicht=FALSE&pShowErg=J&pCaller=`
  (curriculum tree with Pflichtfach / gebundenes Wahlfach / freies Wahlfach labels and the assigned LVs with their lecturers),
  `…/wbLVAngebot.wbShowLVOffer?pStpStpNr=…` and `…/visitenkarte.show_vcard?pPersonenId=…` (title/Funktion). The legacy
  search `wbLv.wbSearchLv` ignores the query without a session cookie: first GET `…/webnav.ini`, keep the cookie jar.
- **u:find** (Uni Wien): see `../README.md` ("Uni Wien u:find" recipes): `vvz.html?semester=2026W` lists all curricula path
  ids; `vvz_sub.html?details=true&path=<id>&semester=2026W` gives modules + courses + lecturers; course page
  `course.html?lv=NNNNNN&semester=2026W` lists lecturers (`ul.lecturers`); person page title in `<span class="name pre">`.
  Raw cache of 2026W already in `../raw/uw/` and parsers `../uw_all_curricula.py`, `../uw_univ_analysis.py`.
- **TISS** (TU Wien): `/api/course/lecturer/{lecturerOid}`; course detail `/course/courseDetails.xhtml?courseNr=&semester=`;
  address book `/adressbuch/adressbuch/fakultaeten`; Studienpläne PDFs (see `../README.md`); existing scripts
  `../tuw_all_curricula.py`, `../tuw_univ_roster.py`, `../tuw_univ_analysis.py`, raw in `../raw/`. Check whether the TISS
  course page or an API field marks "LVA-Leitung" vs "Vortragende"; TISS also has `/api/course/{courseNr}-{semester}`-style
  endpoints — explore `/api/`.
- **KUSSS** (JKU): see `../README.md` (curricula trees by `curId`, `coursecatalogue-searchlvareg.action?curriculumContentKey=`,
  term switch via cookie jar + `POST select-term.action term=2026S`, latin-1 umlaut encoding); the course list has an
  explicit "LVA-Leiter/in" column. Existing scripts `../jku_kusss_*.py/.sh`, raw in `../raw/`.
- **LFU:online** (Innsbruck): lfuonline.uibk.ac.at/public/lfuonline_lv.home, `lfuonline_lv.details?lvnr_id_in=…`,
  curricula `lfuonline_lv.studien`; person pages on uibk.ac.at show titles.
- **WU**: `vvz.wu.ac.at` / `bach.wu.ac.at/z/vvz`, `learn.wu.ac.at`; WU uses PI/LVP/VUE types; curriculum structure in
  "Studienplan" PDFs + "Planpunkte" on vvz; staff titles at `wu.ac.at/.../team` pages / bach.wu.ac.at/d/ ("Mitarbeiter/innen").
- **Angewandte**: base.uni-ak.ac.at/courses/ (JSON? check `base.uni-ak.ac.at/courses/?format=json`), staff at
  dieangewandte.at/personen. **i-med** (Innsbruck med): i-med.ac.at/studium, "MedCampus"? check.
- Be polite (sleep 0.3–0.5 s), cache everything in `raw/`, use UNIQUE script names (several agents share this machine —
  never `pkill -f python`), never use the Chrome browser tools (curl/python only). If something needs a real browser,
  say so and estimate from the next-best public source.
- Austrian umlauts: match persons by full name; surnames collide (Wagner, Müller, Bauer, Huber…). Titles like
  "Univ.-Prof. Dr." in the lecturer string already give the category — use them, but verify against the directory where
  the string is bare.
- Never invent a name, title or number. If a university cannot be done, write summary.md explaining why and what was found.
