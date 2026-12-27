# Sources — core-course teaching at the 22 Austrian public universities

Status 27.12.2026. This file documents every public website and endpoint that was used to determine, for each of
the 22 public universities listed in § 6 Universitätsgesetz 2002,

- (a) the **core courses** of the ordentliche Bachelor- and Master-Studien — a Lehrveranstaltung (LV) listed in the
  curriculum as *Pflichtfach / Pflichtmodul* (`compulsory`) or as *gebundenes Wahlfach / Wahlpflichtfach / Wahlmodul with
  a required minimum* (`compulsory_elective`); freie Wahlfächer, Erweiterungscurricula, Universitätslehrgänge, Doktorat,
  Lehramt and Diplomstudien are outside the headline (Lehramt/Diplom are reported as a separate sensitivity column);
  seminar-type LVs (SE, PS, PV, KO, Kolloquium, thesis seminars, Exkursionen, external Praktika, orientation-only LVs)
  are excluded even when compulsory;
- (b) the **teacher in charge** of each course (LV-Leitung where the campus system exposes such a role; otherwise the rule
  "exactly one lecturer listed → that person; two or more → nobody", flagged per university as `role_field_available`);
- (c) the **job titles / Verwendungen** used to classify a teacher as permanently employed (Univ.-Prof., ao./Assoz. Prof.,
  Univ.-Doz., Senior Lecturer/Scientist/Artist, Vertragslehrer:in = permanent; Ass.-Prof./tenure track, Univ.-Ass.,
  project staff, Lektor:innen, Gastprofessor:innen, emeriti, Privatdozent:innen without a staff function = not permanent;
  clinical and degree-only persons = unknown, not counted).

Terms covered: **2025W, 2026S and 2026W** (a person counts if sole teacher in charge in any of the three). All data were
pulled on 27.12.2026 with plain HTTP clients (no login, no browser automation), with 0.3–0.6 s pauses between requests.
Endpoint patterns below use placeholders such as `<courseId>`, `<termId>`, `<personId>`, `<curriculumVersionId>`; no
request or URL in this file identifies a natural person. The last section documents the sources of the
permanent-staff denominators.

Four universities (Universität Wien, Universität Innsbruck, Medizinische Universität Graz, Universität Mozarteum
Salzburg) had completed their crawls but not their final evaluation at the time of writing; their sources are listed,
all 22 are complete as of 27.12.2026 (Uni Wien: 2026S and 2026W only).

## Shared CAMPUSonline 3 patterns (used by 15 universities)

Most Austrian universities run CAMPUSonline (CO). Two generations are live in parallel and both were used:

| purpose | endpoint pattern (relative to the instance base URL) | notes |
|---|---|---|
| term ids | `ee/rest/slc.lib.tm/semesters` (where enabled) or discovery via `semesterDto.key` in the course list | term ids differ per instance |
| course list per term (JSON) | `ee/rest/slc.tm.cp/student/courses?$filter=termId-eq=<termId>&$skip=<n>&$top=<pageSize>` with `Accept: application/json` | `$top` is capped at 20 or 100 depending on the instance; plain `semesterId=`/`termId=` parameters are ignored, only the `$filter` syntax works. Each record carries `courseNumber`, `courseTitle`, `courseTypeDto.key` (VO/UE/VU/SE/…), `ectsCredits`, `lectureships[]` with `identityLibDto` (names, obfuscated id) and `teachingFunction {key, name}`, plus `displayMoreLectureships` |
| course detail (JSON) | `ee/rest/slc.tm.cp/student/courses/<courseId>` | full `lectureships`, `organisationResponsibleDto` |
| **curriculum positions of a course** (JSON) | `ee/rest/slc.cm.curriculumposition/positions/<courseId>/course/allCurriculumPositions` | one entry per curriculum node the LV hangs on: `studyNameInfoDto` (name, `displayedType` = Bachelorstudium / Masterstudium / Lehramt … / Diplomstudium / Erweiterungsstudium / Universitätslehrgang / Doktoratsstudium, study identifier, curriculum version), node path with labels `(Regelknoten | Modulknoten | Prüfungsknoten – Pflichtfach | Wahlpflichtfach | Wahlfach | Freies Wahlfach)` and **`subjectTypeDto` = Pflichtfach / Wahlpflichtfach / Wahlfach / Freies Wahlfach / Auflage** — this is the compulsory flag. A few courses return HTTP 500 (not assigned to any curriculum, or a broken curriculum version on the server) |
| courses attached to a curriculum node (JSON) | `ee/rest/slc.tm.cp/student/courses?curriculumVersionId=<curriculumVersionId>&$filter=courseFilterResourceId-eq=<b64>;termId-eq=<termId>&$top=100` with `<b64>` = base64 of `ELEMENT;VERSION_ID:<curriculumVersionId>;NODE_ID:<nodeId>` | used where the per-course route was not practical (medical universities, Leoben, Vetmed, Krems) |
| node list of a curriculum (JSON) | `ee/rest/slc.tm.cp/student/courseFilterResources?curriculumVersionId=<curriculumVersionId>` | node ids and codes, but no Pflicht/Wahl kind |
| curricula list (legacy HTML) | `wbStpPortfolio.wbStpList?pOrgNr=1&pLanguageCode=DE&pStpStatus=N|A&pSjNr=<studyYearId>` | all Studienpläne with Studienkennzahl, Studienart (Bachelor-/Master-/Diplom-/Lehramt-/Doktoratsstudium, Universitätslehrgang), version and the `pStpStpNr` = `<curriculumVersionId>` |
| curriculum tree (legacy HTML) | `wbstpcs.showSpoTree?pStStudiumNr=&pSJNr=<studyYearId>&pStpStpNr=<curriculumVersionId>&pStartSemester=W&pFilterType=20&pPageNr=<n>` | fully expanded, 50 rows per page; node kind in the `title` attribute, e.g. `Pflichtfach [Prüfungsknoten]`, `Wahlpflichtfach [Modulknoten]`, `Freies Wahlfach [Modulknoten]`. On several instances only the top level is served (children load via JavaScript) or the page is blocked (403) |
| LVs of a node (legacy HTML, BOKU only) | `cbstpcs.cbCalendarPlan?pStpKnNr=<nodeId>&pSjNr=<studyYearId>&pStpStpNr=<curriculumVersionId>&…` | see BOKU |
| **business card** (legacy HTML) | `visitenkarte.dispatcher?pIdentityNrObf=<obfuscatedId>` → 302 → `visitenkarte.show_vcard?pPersonenId=<obfuscatedId>&pPersonenGruppe=3` | the `<title>` carries the academic title string (Univ.-Prof., ao.Univ.-Prof., Assoz. Prof., Ass.-Prof., Priv.-Doz., em., degrees); body shows the organisational unit (Postadresse/Dienstort) and Lehrbefugnis. There is **no Funktion/Verwendung field** on any instance. Cards of persons who left are withdrawn ("kann nicht mehr eingesehen werden"); the obfuscated id in a lectureship is not always the card id (use the dispatcher). Some instances need the session cookie from `webnav.ini` |
| staff roster by employment group (legacy HTML, where enabled) | `wbpersliste.liste?pOrgNr=<orgId>&pPageNr=<n>` | rows grouped by *Verhältnis* (UniversitätsprofessorIn, Assoziierte ProfessorIn, UniversitätsdozentIn, AssistenzprofessorIn, Senior Scientist/Lecturer, UniversitätsassistentIn, Lehrbeauftragte/r, PrivatdozentIn, im Ruhestand, …) — the best public classification source where available (Uni Graz, Leoben; title-only at TU Graz; login-only at Vetmed) |
| org unit (legacy HTML) | `wborg.display?pOrgNr=<orgId>` | header/tabs only; staff lists mostly JavaScript-loaded |

**Role field in CO 3.** On every CO instance except VetmedOnline the `teachingFunction` of all lectureships has the single
value `V` = "Vortragende*r"; no LV-Leitung/Mitwirkende distinction is exposed publicly (`role_field_available = no`). At
VetmedOnline the keys `L` = "Leiter*in" and `V` = "Vortragende*r" both occur (`yes`). At the Akademie der bildenden Künste
(and by extension Kunstuniversität Linz, same software build) the university website displays "Lehrende_r" vs
"Mitwirkende_r" for the same course, and the REST list contains only the Lehrende_r role — so the REST lecturer list was
taken as the in-charge role there (`yes, implicit`).

Dead ends common to all instances: `wbLv.wbShowLVDetail` (302 into the SPA), `wbStpCs.cbSpoTree` / `wbstpcs.cbshowghks_new`
(404 or empty outside a browser session), `ee/rest/slc.tm.cp/student/{terms,degreeprograms,curriculum}` (404),
`ee/rest/brm.pm.bc/…` (404 or redirect only). University Pure/Elsevier research portals are behind a Cloudflare
JavaScript challenge for scripts and were not usable anywhere.

---

## 1. Universität Wien (`univie`)

- **System / base URL:** u:find, `https://ufind.univie.ac.at/de/` (Vorlesungsverzeichnis and Personenverzeichnis).
- **Curricula and compulsory flag:** `vvz.html?semester=<term>` lists all Studienprogrammleitungen (SPL) with their
  curricula (path ids differ per semester; SPLs 6, 8, 9, 13, 14, 15, 16 nest one level deeper via
  `vvz_sub.html?semester=<term>&path=<subjectPath>`); `vvz_sub.html?details=true&path=<pathId>&semester=<term>` gives the
  curriculum tree with module headings (`h2`–`h4.list levelN`, Pflichtmodul / Wahlmodul / alternative Pflichtmodulgruppe
  wording in the heading text) and course rows (`li.list course`: LV number, type, ECTS). There is no separate compulsory
  field; the module heading text is the flag.
- **Course lists and lecturers:** `course.html?lv=<lvNr>&semester=<term>` — first `ul.lecturers` = all lecturers of the
  LV, then one `ul.lecturers` per group (`h3.group`). **No role field** (`role_field_available = no`). The curriculum row
  shows only the first lecturer's surname, so every core LV needs its course page.
- **Job titles / staff directory:** person page `person.html?id=<personId>` (`span.name pre` = title prefix such as
  Univ.-Prof., ao. Univ.-Prof., Assoz. Prof., Ass.-Prof.; `span.name post` = Privatdoz., PhD, MSc; no Verwendung field);
  organisational-unit page `pvz_sub.html?id=<orgId>` separates **Team** (employees, `div.list mlist`), **Lehrbeauftragte**
  (external lecturers, `div.list llist`) and student staff (`div.list slist`) — used to tell externals from employees.
  The vCard endpoint on `m2-ufind.univie.ac.at` and u:cris person pages carry no title and were not used.
- **Coverage and caveats:** 2026W curricula list 639 entries incl. 184 Erweiterungscurricula (BSc 67 + 28 auslaufend,
  MSc 128 + 26, Lehramt 65 + 63, Diplom 2 + 2); 2026S and 2025W ≈ 278 BSc/MSc/Lehramt/Diplom curricula each. All curriculum
  pages for the three terms and all course pages for 2026S and 2026W were fetched; 2025W course pages were stopped at
  ~19 % because of server slowness, so the headline for Vienna rests on 2026S + 2026W. Final count 27.12.2026: 6 960 core
  BSc/MSc LVs, 71 % with exactly one lecturer; N_core = 553 (compulsory-only 431), a lower bound because u:find shows academic
  titles only (916 untitled staff members excluded).

## 2. Universität Graz (`unigraz`)

- **System / base URL:** UNIGRAZonline (CO 3), `https://online.uni-graz.at/kfu_online/`. The SPA URL
  `…/ee/ui/ca2/app/desktop/#/slc.tm.cp/student/courses?…` is what the university itself named as its § 76 UG course
  directory in its IFG reply of 21.12.2026.
- **Curricula and compulsory flag:** `wbStpPortfolio.wbStpList?pOrgNr=1&pLanguageCode=DE&pStpStatus=N|A&pSjNr=<studyYearId>`
  (1892 = 2026/27, 1872 = 2025/26; N = current, A = expiring); per course
  `ee/rest/slc.cm.curriculumposition/positions/<courseId>/course/allCurriculumPositions` → `subjectTypeDto` (Pflichtfach /
  Wahlpflichtfach / freies Wahlfach) and node-path labels. `compulsory` = Bachelor-/Masterstudium version, every node on the
  path Pflichtfach, no Wahl/Minor/Spezialisierung wording; `compulsory_elective` = ≥1 Wahlpflichtfach node or a chosen
  Minor/Spezialisierung path. Positions are identical across terms for the same LV number.
- **Course lists and lecturers:** `ee/rest/slc.tm.cp/student/courses?$skip=<n>&$top=20&orgId=1&$filter=termId-eq=<termId>`
  (`$top` capped at 20; term ids 384 = 2025W, 385 = 2026S, 424 = 2026W; `ee/rest/slc.lib.tm/semesters` lists them);
  `lectureships[]` with `teachingFunction` — only `V` occurs (`role_field_available = no`). Courses mirrored from other CO
  instances (`foreignInstanceDto`: KUG, TU Graz/NAWI Graz, AAU, PHs) were excluded. Legacy institute offer
  `wblvangebot.wbshowlvoffer?pOrgNr=<orgId>` shows one column "Vortragende*r (Mitwirkende*r)" without role split.
- **Job titles / staff directory:** whole-university roster `wbpersliste.liste?pOrgNr=1&pPageNr=<1..n>` ("Personen –
  aktueller Stand", 50 per page, grouped by *Verhältnis*: Ordentlicher UniversitätsprofessorIn, UniversitätsprofessorIn
  (§ 98/§ 99), VertragsprofessorIn, Assoziierte ProfessorIn, UniversitätsdozentIn, Vertragsdozent/in, AssistenzprofessorIn,
  UniversitätsassistentIn KV, VertragsassistentIn, (Senior) Lecturer, LEC Lecturer, (Senior) Scientists, ProjektmitarbeiterIn,
  Lehrbeauftragte/r, PrivatdozentIn, GastprofessorIn, im Ruhestand, Angestellte/r, …); fallback Visitenkarte via
  `visitenkarte.show_vcard?pPersonenId=<obfuscatedId>&pPersonenGruppe=3`. Wissensbilanz 2025 (unidata.gv.at) table 1.A.4 for
  the share of § 99 Abs 1 fixed-term professors.
- **Coverage and caveats:** 164 Bachelor/Master curriculum versions (113 programme names) for 2025/26–2026/27; 104 programme
  names have ≥1 core LV, 9 missing (translation/Romance masters not modelled in CO, two NAWI-Graz masters taught partly at
  TU Graz). All faculties, all three terms (≥ 99 % of own LVs staffed). `role_field_available = no`; 29 % of core offerings
  have 2+ lecturers and count for nobody. N_core = 455 (compulsory-only 362); lower bound w.r.t. roles and unmapped
  programmes, upper bound w.r.t. § 99 Abs 1 fixed-term chairs (59 of 264 professors university-wide) → range ≈ 400–510.

## 3. Universität Innsbruck (`uibk`)

- **System / base URL:** LFU:online, `https://lfuonline.uibk.ac.at/public/`.
- **Curricula and compulsory flag:** tree `lfuonline_lv.home?r=<rubricId>` (one level per request: faculty → Studium →
  module group → module → LV rows). Rubric ids are semester-specific; the semester is a session setting
  (`lfuonline_lv.home?sem_id_in=<term>&suche_in=` with a cookie jar). The compulsory flag is the **module-group label** in
  the tree path (Pflichtmodule / Wahlmodule / STEOP / Studienabschnitt / Unterrichtsfach). Programme info pages
  `https://www.uibk.ac.at/de/studien/<slug>/<year>/`. `lfuonline_lv.studien` does not exist (404).
- **Course lists and lecturers:** `lfuonline_lv.details?sem_id_in=<term>&lvnr_id_in=<lvId>` — field "Lektor/in/n/en" lists
  every lecturer with academic title and a link `people.vcard?id=<guid>`, plus Institut, type/hours, ECTS and
  Modulzuordnung. **No LV-Leitung distinction** (`role_field_available = no`). Module sheets
  `pk203.kurse_anzeigen?id_in=<moduleId>&sem_id_in=<term>` (Modulverantwortung) are module-level and were not used for counting.
- **Job titles / staff directory:** `people.vcard?id=<guid>` (title string, institutes; no Verwendung);
  `people.search?lname=&fname=` (name + Zuordnung); institute staff pages `https://www.uibk.ac.at/de/<institute>/staff/`
  carry the Verwendung (Senior Lecturer, Universitätsassistent:in, Post-Doc, Ass.-Prof., Professur für …).
  Wissensbilanz 2024 PDF under `www.uibk.ac.at/media/filer_public/…/wissensbilanz-2024.pdf`.
- **Coverage and caveats:** 2026W tree: 184 programmes (105 MA, 69 BA, 6 Diplom, 4 Lehramt); Lehramt subtrees crawled for
  2026W only; interdisciplinary offers, Erweiterungsstudien, Wahlpakete, Aurora, Microcredentials, Doktorat and ULGs skipped.
  Final count 27.12.2026: 8 019 core LV rows over three terms, 5 999 with exactly one lecturer; N_core = 435 (compulsory-only 359),
  a lower bound because 726 sole lecturers carry no resolvable job title (LFU:online shows academic degrees only and
  uibk.ac.at has no central role directory).

## 4. Medizinische Universität Wien (`meduniwien`)

- **System / base URL:** Med.Campus (CO 3), `https://campus.meduniwien.ac.at/med.campus/`.
- **Curricula and compulsory flag:** `wbstpportfolio.wbStpList?pOrgNr=1&pLanguageCode=DE&pStpStatus=N&pSjNr=<studyYearId>`
  (1807 = 2026/27, 1806 = 2025/26); expanded tree
  `wbstpcs.showSpoTree?pStStudiumNr=&pSJNr=<studyYearId>&pStpStpNr=<curriculumVersionId>&pStartSemester=W&pFilterType=20&pPageNr=<n>`
  — node kind in `title="Pflichtfach [Prüfungsknoten]"` etc. (Pflichtfach, Wahlpflichtfach, Wahlfach, Freies Wahlfach),
  inherited from module to LV. Node → LV mapping via the `courseFilterResourceId` REST filter (shared table), term ids
  148 = 2025W, 149 = 2026S, 150 = 2026W.
- **Course lists and lecturers:** REST course list / detail (shared table); `teachingFunction` always `V`
  (`role_field_available = no`); `displayMoreLectureships = true` means ≥4 lecturers (never sole).
- **Job titles / staff directory:** Visitenkarte via `visitenkarte.dispatcher?pIdentityNrObf=<obfuscatedId>` (title string
  + Postadresse). Priv.-Doz. without professor title → `clinical` (unknown).
- **Coverage and caveats:** no Bachelor programme; all 5 ordentliche Master curriculum versions scanned (Medical
  Informatics, Medizinische Informatik — joint with TU Wien, only the MedUni-taught LVs are in Med.Campus —, Molecular
  Precision Medicine ×2, Psychotherapie from 2026W); Diplom Humanmedizin and Zahnmedizin scanned as secondary column.
  Core LV rows: BSc/MSc 83 (25 with a sole lecturer), Diplom 314. N_core = 5 (compulsory-only 0; incl. Diplom 7) — block
  teaching with several Vortragende counts for nobody by construction; essentially complete for what the system shows.

## 5. Medizinische Universität Graz (`medunigraz`)

- **System / base URL:** MEDonline (CO 3), `https://online.medunigraz.at/mug_online/` (the host did not accept direct
  connections from the crawling machine; requests were relayed through a proxy server).
- **Curricula and compulsory flag:** as Med.Campus: `wbstpportfolio.wbStpList?…&pSjNr=<studyYearId>` (1918 = 2026/27,
  1898 = 2025/26), expanded `wbstpcs.showSpoTree?…&pFilterType=20&pPageNr=<n>` with node kinds Pflichtfach /
  Wahlpflichtfach / Wahlfach / Freies Wahlfach; node → LV via the `courseFilterResourceId` REST filter, term ids
  229 = 2025W, 230 = 2026S, 231 = 2026W.
- **Course lists and lecturers:** REST course list / detail (shared table); `teachingFunction` always `V`
  (`role_field_available = no`). LV types kept include SU, TL, KU, CP, IL; PV, WK, EX excluded.
- **Job titles / staff directory:** Visitenkarte via `visitenkarte.dispatcher?pIdentityNrObf=<obfuscatedId>`.
- **Coverage and caveats:** 6 curriculum versions from the 2026/27 list plus 2 from 2025/26 (BSc Humanmedizin, Diplom
  Zahnmedizin) harvested for all three terms. Final count 27.12.2026: N_core = 2 (compulsory-only 2); the BSc Humanmedizin
  yields no sole-lecturer course at all (block teaching with many lecturers), both counted persons come from the nursing and
  health-science masters. Including the Diplom programmes: 7.

## 6. Medizinische Universität Innsbruck (`i-med`)

- **System / base URL:** i-med inside (CO 3), `https://inside.i-med.ac.at/online/` (linked from i-med.ac.at/studium;
  curricula PDFs also under i-med.ac.at/studium and the Mitteilungsblatt).
- **Curricula and compulsory flag:** `wbstpportfolio.wbStpList?…&pSjNr=<studyYearId>` (1929 = 2026/27, 1909 = 2025/26);
  expanded `wbstpcs.showSpoTree?…&pFilterType=20&pPageNr=<n>` with node kinds Pflichtfach / Wahlpflichtfach / Wahlfach /
  Freies Wahlfach; node → LV via the `courseFilterResourceId` REST filter, term ids 253 = 2025W, 254 = 2026S, 255 = 2026W.
- **Course lists and lecturers:** REST course list / detail (shared table); `teachingFunction` always `V`
  (`role_field_available = no`).
- **Job titles / staff directory:** Visitenkarte via `visitenkarte.dispatcher?pIdentityNrObf=<obfuscatedId>`; lecturers
  filed under the org unit "Externe Lehrende" (e.g. Universität Innsbruck staff in joint modules) → external.
- **Coverage and caveats:** 4/4 ordentliche BSc/MSc curricula (BSc + MSc Molekulare Medizin, MSc Psychotherapie from
  2026W, MSc Pharmaceutical Sciences — joint with Universität Innsbruck, 0 LVs in i-med inside); Diplom Humanmedizin and
  Zahnmedizin as secondary column; PhD, 5 ULGs, 3 Erweiterungsstudien excluded. Core LV rows: BSc/MSc 125 (35 sole),
  Diplom 213 (46 sole). N_core = 12 (compulsory-only 12; incl. Diplom 21); complete for what the system shows, lower bound
  for joint programmes hosted elsewhere.

## 7. Paris Lodron Universität Salzburg (`plus`)

- **System / base URL:** PLUSonline (CO 3), `https://online.uni-salzburg.at/plus_online/` (the `online.plus.ac.at` host
  does not resolve).
- **Curricula and compulsory flag:** `wbStpPortfolio.wbStpList` (154 Studien incl. ULG/Doktorat; study-year ids 1823 =
  2026/27, 1822 = 2025/26); per course `allCurriculumPositions` → `displayedType` and `subjectTypeDto` (Pflichtfach →
  compulsory; Wahlpflichtfach → compulsory_elective; Freies Wahlfach → not core; null → by node names: Pflichtmodul… →
  compulsory, Wahlmodul/Wahlbereich/Schwerpunkt/Vertiefung → compulsory_elective). Legacy tree only top-level (JS children).
- **Course lists and lecturers:** `ee/rest/slc.tm.cp/student/courses?$top=100&$skip=<n>&$filter=termId-eq=<termId>` (term
  ids 204 = 2025W, 205 = 2026S, 206 = 2026W; `$top` > 100 silently falls back to 20); course detail returns an empty
  resource for courses not publicly released (~40 %). `teachingFunction` only `V` across 14 885 courses
  (`role_field_available = no`).
- **Job titles / staff directory:** Visitenkarte via `visitenkarte.dispatcher?pIdentityNrObf=<obfuscatedId>` (needs the
  `webnav.ini` cookie; academic title only); Fachbereich staff pages on `https://www.plus.ac.at/` (34 Fachbereiche from
  `/die-universitaet/fakultaeten/fachbereiche/`, each with a "Mitarbeiter*innen"/"Team" page whose URL pattern differs per
  Fachbereich) — function prefixes (Univ.-Prof., Ap. Prof., Assoz. Prof., Ass.-Prof., Sen.Sc., Sen. Lect., Univ.-Ass.,
  Proj.-Ass., Stud.-Ass., Hon.-Prof.) and section headers ("Senior Scientist", "Lehrbeauftragte", "Professoren im
  Ruhestand"). Pure portal blocked.
- **Coverage and caveats:** 95 curriculum versions of 77 ordentliche BSc/MSc Studien, 77/77 with ≥1 core row; 3 195
  headline core course rows (73 with no public lecturer, 792 with 2+ lecturers). `role_field_available = no`. N_core = 313
  (compulsory-only 291; incl. Lehramt/Diplom 342) is a **lower bound**: 289 sole teachers could not be classified because
  Visitenkarten show no Verwendung and several Fachbereich pages list no functions (≈ 385 if all unknowns with ≥3 core
  courses were permanent).

## 8. Technische Universität Wien (`tuwien`)

- **System / base URL:** TISS, `https://tiss.tuwien.ac.at/`. All JSF pages need the DeltaSpike client-window handshake
  (cookie `dsrwid-123=7777` plus `&dswid=7777&dsrid=123`), otherwise a JavaScript shell is returned.
- **Curricula and compulsory flag:** `/curriculum/studyCodes.xhtml` (182 curricula with keys);
  `/curriculum/public/curriculum.xhtml?key=<curriculumKey>&semester=<year>&semesterCode=<term>&viewAcademicYear=true`
  (academic-year tree: Prüfungsfach → Modul → LV item → concrete course numbers). The compulsory flag is the
  **"Verbindlichkeit"** column of the course page's Curricula table (Pflichtfach / Gebundenes Wahlfach / Freifach / Keine
  Angabe); where it is "Keine Angabe" for whole curricula, the Studienplan PDF appendix (module marks: unmarked = Pflicht,
  "+" = enge Wahl, "*" = Wahl) and tree-context names (Pflichtmodul, Wahlmodul, Vertiefung, …) were used.
- **Course lists and lecturers:** `/course/courseDetails.xhtml?courseNr=<courseNr>&semester=<term>&locale=de` — "Vortragende
  Personen" as a flat list linked to the address book; XML API `/api/course/<courseNr>-<term>` (`<lecturers><oid>` list +
  separate `<tutors>`) and `/api/course/lecturer/<lecturerOid>?semester=<term>`. **No LVA-Leitung marker** anywhere
  (`role_field_available = no`); the stored order looks like "Leiter first" but cannot be verified, so it was reported only as
  a sensitivity.
- **Job titles / staff directory:** TISS Adressbuch person page `/adressbuch/adressbuch/person/<personId>` — title
  (`span.vorangestellte-titel`) and Funktionen (Senior Scientist, Univ.Ass., Lehrbeauftragte/r, "zugeteilt", …);
  `/adressbuch/adressbuch/fakultaeten` for org-unit listings. "Univ.Doz." persons are mostly external affiliates, "Senior
  Prof." is post-retirement, bare "Prof." is a Berufstitel.
- **Coverage and caveats:** 63 curricula (21 BSc, 41 MSc, 1 Lehramt UF Darstellende Geometrie) × academic years 2025/26 and
  2026/27, all fetched; 6 081 course×semester pairs, 4 948 course pages, 3 501 core rows = 2 316 distinct courses (1 655
  compulsory, 1 756 compulsory_elective). `role_field_available = no` (34 % of core rows have exactly one lecturer).
  N_core = 291 (compulsory-only 158): lower bound w.r.t. roles (526 under a "first-listed = Leiter" reading), upper bound
  w.r.t. permanence (title-based). IFG reply of 22.12.2026 gives 691 permanent scientific staff for the denominator.

## 9. Technische Universität Graz (`tugraz`)

- **System / base URL:** TUGRAZonline (CO 3), `https://online.tugraz.at/tug_online/`.
- **Curricula and compulsory flag:** `wbStpPortfolio.wbStpList` (study-year ids 1686 = 2025/26, 1687 = 2026/27; legacy
  tree pages return 403 for scripts); per course `allCurriculumPositions` → `subjectTypeDto` Pflichtfach → compulsory;
  Wahlpflichtfach and **Wahlfach** → compulsory_elective (at TU Graz "Wahlfach" denotes the curriculum's Wahlmodul /
  Wahlfachkatalog with a choose-k rule, verified against a curriculum PDF); Freies Wahlfach ignored.
- **Course lists and lecturers:** `ee/rest/slc.tm.cp/student/courses?$skip=<n>&$top=20&$filter=termId-eq=<termId>&$orderBy=courseNumber`
  (term ids 153 = 2025W, 154 = 2026S, 155 = 2026W; `$top` capped at 20); `teachingFunction` only `V` over 23 026 records
  (`role_field_available = no`); "N.N." placeholder lecturers dropped.
- **Job titles / staff directory:** Visitenkarte `pl/ui/$ctx/visitenkarte.dispatcher?pIdentityNrObf=<obfuscatedId>`
  (title + Postadresse, no Funktion); org-unit person lists `wbpersliste.liste?porgnr=<orgId>` (names + titles only);
  institute websites reached from `https://www.tugraz.at/fakultaeten-und-institute/ueberblick-fakultaeten-und-institute`
  → people/team pages with group headings ("Senior Scientist", "Universitätsassistent*innen", "Lehrbeauftragte"); a degree
  heuristic (no doctorate → prae-doc/student staff) and targeted web research on institute and employer pages for the
  remainder. Wissensbilanz 2025 PDF on tugraz.at (table 1.A.4: 6 § 99 Abs 1 fixed-term professors).
- **Coverage and caveats:** all 56 ordentliche BSc/MSc programmes (19 BSc, 37 MSc; 88 SPO versions) incl. NAWI Graz and
  KUG joint programmes; all 23 026 course records of the three terms, curriculum positions for every non-seminar course
  number; 4 997 core BSc/MSc LV rows (1 360 without a named lecturer). `role_field_available = no`. N_core = 271
  (compulsory-only 173) is essentially complete for the rule as stated (±3 from inferred classifications; a few Senior
  Scientists may be fixed-term; 2026W assignments still being completed).

## 10. Montanuniversität Leoben (`unileoben`)

- **System / base URL:** MUonline (CO 3), `https://online.unileoben.ac.at/mu_online/`.
- **Curricula and compulsory flag:** `wbStpPortfolio.wbStpList` (53 curricula; only the current SPO version per programme);
  expanded legacy tree `wbstpcs.showSpoTree?…&pSJNr=1876&pStpStpNr=<curriculumVersionId>&pStartSemester=W&pFilterType=20&pPageNr=<n>`
  — node tooltips "Pflichtfach / Wahlpflichtfach / Wahlfach / Freies Wahlfach [Prüfungs-/Modul-/Regelknoten]",
  "Studienschwerpunkt", "Vertiefungsrichtung", "Fachwahl", "Studienzweig". Pflichtfach → compulsory; Wahlpflichtfach /
  gebundenes Wahlfach / Schwerpunkt / Vertiefung / Studienzweig / Fachwahl → compulsory_elective; Freie Wahlfächer excluded.
  Courses per node via the `courseFilterResourceId` REST filter (one query per highest type-homogeneous node).
- **Course lists and lecturers:** `ee/rest/slc.tm.cp/student/courses?$filter=termId-eq=<termId>&$top=100&$skip=<n>` (term
  ids 1034 = 2025W, 1035 = 2026S, 1036 = 2026W); `teachingFunction` only `V` for all 6 499 lectureships
  (`role_field_available = no`).
- **Job titles / staff directory:** org tree `wborg.display?pOrgNr=1` (Lehrstühle via
  `wborg.display_virtuell?pOrgNr=<orgId>&pOrgTyp=680`) → staff lists `wbpersliste.liste?porgnr=<orgId>&pPageNr=<n>` for all
  226 org units with the **Verhältnis** column (Universitätsprofessor/in KV, Assoziierte/r Professor/in, Universitätsdozent/in,
  Assistenzprofessor/in, Senior Scientist, Senior Lecturer, Universitätsassistent/in KV, Angestellte/r § 27 – wissenschaftlich,
  Lektor/in, Account-Verlängerung LB, Emeritierte/r …) — decisive; Visitenkarte
  `visitenkarte.show_vcard?pPersonenId=<obfuscatedId>&pPersonenGruppe=3` as fallback (85 of 245 cards withdrawn).
- **Coverage and caveats:** all 40 current SPO versions of 13 BSc + 27 MSc programmes (older versions not scanned; 2
  Doktorate, 10 ULGs, 1 Vorstudienlehrgang excluded); 1 615 core LV rows (930 with one lecturer, 679 with ≥2).
  `role_field_available = no`. N_core = 96 (compulsory-only 56) is a **lower bound** (multi-lecturer LVs, current SPO
  versions only, 30 unresolved persons); the professor + assoc_prof core is 52.

## 11. Universität für Bodenkultur Wien (`boku`)

- **System / base URL:** BOKUonline (CO 3 + legacy PL/SQL pages), `https://online.boku.ac.at/BOKUonline/`.
- **Curricula and compulsory flag:** `wbStpPortfolio.wbStpList?pSjNr=1980&…&pStpStatus=N&pOrgNr=1` (1980 = 2026/27 — the
  only study year served publicly; 2025/26 returns "Keine Einträge"); SPO root `wbstpcs.showSpoTree?…` (top-level nodes
  such as `[xxx-P] Pflichtmodule`, `[xxx-W] Wahlmodule`, `[xxx-FW] Freie Wahlmöglichkeiten`, `Masterarbeit und Defensio`);
  node expansion `wbStpCs.cbSpoTree?…&pStpKnotenNr=<nodeId>&…`; **LVs of a node** via the legacy print view
  `cbstpcs.cbCalendarPlan?pStpKnNr=<nodeId>&pSjNr=1980&pStpStpNr=<curriculumVersionId>&pStpSTypNr=10000&pStpKnTypNr=3&pOrgNr=1&pAllItemsSelected=J&pStartSemester=W`
  (one row per LV in the subtree: REST course id, LV-Nr, type, P/W/Dr assignment counts, persons with Mitwirkende in
  parentheses). Compulsory flag = node code/label: `-P` Pflichtmodule/Pflichtlehrveranstaltungen → compulsory; `-W`
  Wahlmodule/Wahllehrveranstaltungen/Specialisation (all with ECTS minima) → compulsory_elective; `-FW`, thesis, partner-
  university and "Fremdsprachige LV" nodes excluded. Core status for 2025W/2026S inherited via the stable LV-Nr.
- **Course lists and lecturers:** `ee/rest/slc.tm.cp/student/courses?$filter=termId-eq=<termId>&$skip=<n>&$top=20` (term
  ids 104 = 2025W, 105 = 2026S, 106 = 2026W; `$top` capped at 20; `semesterId-eq` ignored); `teachingFunction` only `V`;
  Mitwirkende appear only in the legacy calendar plan, not in REST (`role_field_available = no`).
- **Job titles / staff directory:** department rosters `https://boku.ac.at/<dept>/personen` for agri, btlw, lawi, nwnr,
  oekb, wiso (`div.filterable.person` blocks with a `Funktion` field: Senior Scientist, Universitätsassistent/in, wiss.
  Projektmitarbeiter/in, Lektor/in, Privatdozent/in, Assoziierte*r Professor*in (§ 94 UG), Professor/in,
  Assistenzprofessor/in, Senior Lecturer, Leiter/Stellvertreter, im Ruhestand) and person pages
  `https://boku.ac.at/personen/person/<obfuscatedId>` — the same obfuscated identity key as in BOKUonline REST (exact join,
  after resolving secondary identities through `visitenkarte.dispatcher?pIdentityNrObf=<obfuscatedId>`).
- **Coverage and caveats:** 41/41 BSc/MSc curricula (7 BSc, 34 MSc; one double-degree MSc has no LVs in the tree); 2 290
  core LV offerings = 1 421 distinct LV-Nrs (948 with one Vortragende*r, 1 342 with 2+). `role_field_available = no`.
  N_core = 187 (compulsory-only 108; 174 without leadership-function inferences) is a **lower bound** w.r.t. roles,
  50 unresolved persons and the 2026/27-only curriculum structure, but broad w.r.t. compulsory_elective (BOKU masters are
  mostly large Wahl pools — use the compulsory-only variant for a strict reading).

## 12. Veterinärmedizinische Universität Wien (`vetmed`)

- **System / base URL:** VetmedOnline (CO 3), `https://online.vu-wien.ac.at/VUWonline/` (online.vetmeduni.ac.at redirects).
- **Curricula and compulsory flag:** `wbStpPortfolio.wbStpList` (19 curricula, study-year id 2087 = 2026/27); expanded legacy
  tree `wbstpcs.showSpoTree?…&pFilterType=20&pPageNr=<n>` with tooltips Pflichtfach / Wahlpflichtfach / Wahlfach / Freies
  Wahlfach (incl. `[Angebotsknoten]`); courses per node via the `courseFilterResourceId` REST filter. The university's own
  Vorlesungsverzeichnis page under `/studium/studienorganisation/vorlesungsverzeichnis/` lists which SPO trees it publishes.
- **Course lists and lecturers:** `ee/rest/slc.tm.cp/student/courses?$filter=termId-eq=<termId>&$top=100&$skip=<n>` (term
  ids 238 = 2025W, 239 = 2026S, 240 = 2026W); `teachingFunction.key` ∈ {`L` "Leiter*in", `V` "Vortragende*r"} — the only CO
  instance with an explicit in-charge role (`role_field_available = yes`); one Leiter*in per LV.
- **Job titles / staff directory:** Visitenkarten and `wbpersliste.liste` **require login**; vetmeduni.ac.at team pages are
  JavaScript-rendered. Used instead: the site search `https://www.vetmeduni.ac.at/suche?q=<name>` (title tokens preceding
  the name in news snippets), the VetDoc/VIVO research portal `https://vetdoc.vetmeduni.ac.at/vivo/search?querytext=<name>&classgroup=…people`
  → `/vivo/display/per_<id>` (degree and CV text), and targeted web searches for the remaining headline persons.
- **Coverage and caveats:** 6 ordentliche BSc/MSc curricula found; 4 scanned with courses (BSc Biomedizin und Biotechnologie,
  MSc Vergleichende Biomedizin, MSc Digitalisierung im Tiergesundheitsmanagement, MSc Human-Animal Interactions, MSc
  Wildtierökologie), 2 have their LVs in partner systems (BSc Pferdewissenschaften via BOKUonline, MSc Evolutionary Genomics
  via u:find) → gap; Diplom Veterinärmedizin as secondary column. 695 core LV rows (234 BSc/MSc). `role_field_available =
  yes`. N_core = 32 (compulsory-only 28; incl. Diplom 52) is a **lower bound** (partner-hosted programmes, 7 unresolved,
  Priv.-Doz.-only persons counted external); 30 if two flagged professor classifications are wrong. "KV Konversatorium" is
  Vetmed's standard lecture format and was counted (23 persons without any Konversatorium type).

## 13. Wirtschaftsuniversität Wien (`wu`)

- **System / base URL:** eVVZ (legacy Perl), `https://vvz.wu.ac.at/cgi-bin/vvz.pl?<params>` with `;`-separated parameters and
  `S=<term>;LANG=DE;U=H` (terms 25W, 26S, 26W); mobile VVZ `https://bach.wu.ac.at/d/mvvz/` (not needed).
- **Curricula and compulsory flag:** Studienplan tree `C=O;LV=2;L2=<studyPlanId>;SP=<studyPlanId>` and children
  `LV=3;L3=…`, `LV=4;L4=…`, `LV=5;L5=…;LF=<specialisationId>` (root node ids change per term — discover by label
  "Bachelorstudien"/"Masterstudien"). The compulsory flag is the **node path**: STEOP, Common Body of Knowledge,
  Hauptstudium, Main Program Phase, Pflichtfächer of a Studienzweig, MSc Pflichtmodule → compulsory; Spezialisierung/SBWL,
  Komplementärfach, Professional Development, Wahlpflichtfach, Vertiefung, Kompetenzfeld, Track, MSc "Wahlfach"/"Electives"
  (closed lists with a minimum) → compulsory_elective; Freie Wahlfächer, Courses Abroad, thesis, Praktika excluded.
  Studienplan PDFs under `www.wu.ac.at/fileadmin/wu/h/structure/servicecenters/studieninfo/Studienpläne/` and
  `…/programs/bachelor/bbe/Curriculum/`. Planpunkt pages `C=U;P=<planpunktId>` carry ECTS (not crawled).
- **Course lists and lecturers:** course detail `C=L;I=<courseNr>;S=<term>` has an explicit **"LV-Leiter/in"** row (one or
  more persons, each with full academic title and a `C=P;N=<personId>` link); WU lists no Mitwirkende at all
  (`role_field_available = yes`). Institute index `C=V;LV=4;L2=S;L3=V;L4=A` and `C=N;N=<instituteId>` for the home
  institute of each course; `C=I;…;L4=V` = alphabetical lecturer list of the term.
- **Job titles / staff directory:** the eVVZ title string (Univ.Prof., o.Univ.Prof., ao.Univ.Prof., Assoz.Prof., Univ.Doz.,
  Ass.Prof./Assist.Prof., em., Hon.Prof., Gastprof., PD) is decisive where present; otherwise institute team pages on
  `https://www.wu.ac.at/<institute>/…/team` (heterogeneous TYPO3 pages with role texts such as "Senior Lecturer", "Teaching
  and Research Associate", "Lektor:in", "Assistant Professor", or headings "Academic Faculty"/"External Lecturers"; list of
  institutes from `/universitaet/organisation/akademische-einheiten/departments-institute`). WU Personensuche
  (`bach.wu.ac.at/d/directory/`) requires login; the Pure portal is blocked.
- **Coverage and caveats:** all 3 BSc and 16 MSc programmes incl. parallel curriculum versions (24/24/30 programme versions
  in 25W/26S/26W); 4 996 core course instances (3 089 with a sole LV-Leiter/in). `role_field_available = yes`. N_core = 204
  (compulsory-only 167) is a **lower bound**: 597 sole LV-Leiter/innen without a professor-type title could not be matched
  to a team-page role (hard floor 191 professors by title; ≈ 250–300 plausible if most doctorate-holding unresolved
  teachers with ≥3 courses are Senior Lecturers).

## 14. Johannes Kepler Universität Linz (`jku`)

- **System / base URL:** KUSSS public course catalogue, `https://www.kusss.jku.at/kusss/`.
- **Curricula and compulsory flag:** curriculum selector `coursecatalogue-start.action` (117 BSc/MSc/Lehramt/Diplom
  curricula: 24 BSc, 43 MSc, 37 BSc Lehramt, 11 MSc Lehramt, 2 Diplom); tree
  `coursecatalogue-get-currbranches-or-segments.action?curId=<curriculumId>&set.listsubjects-overview.treeView.expandAll=true`.
  KUSSS does **not** label Pflicht/Wahl; compulsoriness was derived from **ECTS arithmetic**: a segment whose ECTS equals the
  sum of its children requires every child → compulsory along the whole ancestor chain; any ancestor with ECTS < children sum
  = choose-k → compulsory_elective; segments named "Freie Studienleistungen / Freie Wahlfächer / Free Electives" excluded.
- **Course lists and lecturers:** per curriculum
  `coursecatalogue-searchlvareg.action?curriculumContentKey=<contentKey>&sortParam0courses=lvaName&asccourses=true&direct=true`
  after switching the term with a cookie jar (`GET coursecatalogue-start.action` then `POST select-term.action` with
  `term=<term>`); the list has an explicit **"LVA-LeiterIn"** column and no Mitwirkende column (`role_field_available =
  yes`); names are latin-1 percent-encoded in the row links. Course detail `lvaregistrationlist.action?…` adds the Institut.
- **Job titles / staff directory:** jku.at team list pages (`/…/team/`, ~230 from the sitemap; tables with Funktion or
  section headings) and person pages (`/…/team/<slug>/`, H1 title + `profile_position`); institute sites with their own
  domains (ins, ssw, risc, se.jku.at staff/people pages); TNF Fachbereich pages; the jku.at Solr autosuggest
  `https://www.jku.at/suche/autosuggest.json?tx_solr[queryString]=<name>` (full page text, title tokens directly before the
  name); the informatics professor roster compiled on 24.12.2026. Pure (research.jku.at) blocked, FoDok 503.
- **Coverage and caveats:** 117/117 trees and course lists for all three terms (96 % of list rows matched to a tree row);
  7 811 LV-term rows, 4 831 distinct LV numbers, ~2 200–2 450 core BSc/MSc LVs per term. `role_field_available = yes`.
  N_core = 360 (compulsory-only 293; strict variant without "Wissenschaftliche Mitarbeiter*innen"-heading evidence 294;
  incl. Lehramt/Diplom 390) is a **lower bound**: 280 sole LVA-LeiterInnen (29 %) have no verifiable title (Kepler
  Universitätsklinikum clinicians, AI/CS junior staff). IFG reply of 22.12.2026: ≈ 422 permanent scientific staff.

## 15. Universität Klagenfurt (`aau`)

- **System / base URL:** AAU Campus (in-house system, not CAMPUSonline), `https://campus.aau.at/`.
- **Curricula and compulsory flag:** every course page carries a **"Position im Curriculum"** block: Studium (SKZ, version)
  → "Fach: … (Pflichtfach | Wahlfach | Freifach)" → module → LV. Pflichtfach → compulsory; Wahlfach (= gebundene
  Wahlfächer, choose-from-list baskets incl. Liberal-Arts majors/minors) → compulsory_elective; Freifach excluded.
  Doktorat, Erweiterungsstudium, ULG, "Besonderer Studienbereich" excluded. The official Studienangebot list on www.aau.at
  could not be fetched (see below).
- **Course lists and lecturers:** whole-term list `https://campus.aau.at/studien/lvliste.jsp?semester=<term>` (one page,
  ~1 800 LVs); course detail `https://campus.aau.at/studium/course/<courseId>` — field "Lehrende/r" (all lecturers with
  title prefix), "Tutor/in/Innen" separate; no LV-Leitung distinction (`role_field_available = no`).
- **Job titles / staff directory:** titles taken **only from the lecturer string** on the course page (AAU prints the
  Verwendung as prefix: Univ.-Prof., Assoc.-Prof., Ass.-Prof., Sen. Scientist, Sen. Lecturer, Univ.-Ass., Postdoc-Ass.,
  Univ.-Lekt., …); `https://campus.aau.at/layoutdoku/popover/person/<personId>` for the organisational unit (fresh session
  cookie required). All of www.aau.at (staff pages, Mitteilungsblatt, Studienangebot) is behind a CrowdSec JavaScript
  challenge for non-browser clients and was not usable.
- **Coverage and caveats:** 26 BSc + 35 MSc curriculum versions (22 + 31 Studienkennzahlen) + 50 Lehramt versions with ≥1
  core LV; 5 394/5 394 course pages parsed; 3 429 core BSc/MSc LV rows (2 958 with one lecturer). `role_field_available =
  no`. N_core = 221 (compulsory-only 198; incl. Lehramt 237) is a **lower bound**: 402 of 774 sole teachers carry no
  Verwendung prefix and stay unknown (upper bound 623 is not realistic).

## 16. Universität für angewandte Kunst Wien (`dieangewandte`)

- **System / base URL:** base Angewandte, `https://base.uni-ak.ac.at/courses/`; curricula PDFs
  `https://studien.homepage.uni-ak.ac.at/curricula/`; Mitteilungsblätter on dieangewandte.at.
- **Curricula and compulsory flag:** study plans from the `select-studyplan` options on `/courses/` (46 Studienrichtungen);
  `GET /api/curricula?studyplan=<studyPlanId>` (double-URL-encoded) → Studienplanfächer; `GET /api/curriculumparts?curriculum=<fachId>`
  → Fächer with ECTS. Each course page lists its "Studienplanzuordnung" (Studienrichtung → Studienplanfach → Fach with
  curriculum id). base has no Pflicht/Wahl flag; rule used: Studienplanfach "Freie Wahlfächer / Lehrangebote nach Wahl /
  Mitbelegung" → excluded; Fach named "frei wählbar / nach Wahl / Wahlbereich / Angebote außerhalb" → compulsory_elective;
  thesis → excluded; otherwise compulsory only if the Fach has exactly one distinct course title in the term, else
  compulsory_elective. Level from the study-plan code (…UBA = BSc, …UMA = MSc, …U00 = Diplom, Lehramt).
- **Course lists and lecturers:** listing `/courses/?select-semester=<term>&page=<n>` (also filters by study plan /
  curriculum part); course page `/courses/<term>/<lvNr>/` shows exactly **one "Lehrende*r"** link (Mitwirkende are not
  displayed) → no explicit role field, but the displayed person is the responsible lecturer; co-led courses cannot be detected.
- **Job titles / staff directory:** dieangewandte.at person pages (`main.jart?…&Pe-Id=<personId>`), whose H1 carries the
  Verwendung title (Univ.-Prof., Sen.Art., Sen.Lect., Sen.Sc., VL = Vertragslehrer:in, Univ.-Ass., Univ.-Lekt.) and the
  organisational units.
- **Coverage and caveats:** 35 of 46 Studienrichtungen in scope (4 BA, 11 MA, 10 Diplom, 10 Lehramt; Doktorate,
  Erweiterungsstudien, Mitbelegung excluded); all 2 821 course pages of the three terms; 1 042 BA/MA core course×programme
  rows (27 without lecturer). N_core = 128 (compulsory-only 28; incl. Diplom/Lehramt 171) is a best estimate: Sen.Art./
  Sen.Lect. titles do not reveal fixed-term contracts, Univ.-Lekt. (externally contracted) are not permanent; strict lower
  bound 28 (professors only), upper bound 143 incl. unknowns. Compulsory vs compulsory-elective is heuristic.

## 17. Universität für Musik und darstellende Kunst Wien (`mdw`)

- **System / base URL:** mdwOnline (CO 3), `https://online.mdw.ac.at/mdw_online/`.
- **Curricula and compulsory flag:** `wbStpPortfolio.wbStpList` (249 entries, mostly Lehrgänge; study-year ids 1929 =
  2025/26, 1949 = 2026/27); per course `allCurriculumPositions` → `displayedType` (Bachelorstudium / Masterstudium /
  Lehramtsstudium / Diplomstudium / Erweiterungsstudium / Vorbereitungslehrgang) and `subjectTypeDto` (Pflichtfach →
  compulsory; Wahlpflichtfach → compulsory_elective; Wahlfach, Freies Wahlfach, Auflage → excluded). About 7.5 % of LVs
  return HTTP 500 from this endpoint because one curriculum version on the server is broken (validFrom > validTo).
- **Course lists and lecturers:** `ee/rest/slc.tm.cp/student/courses?$filter=termId-eq=<termId>&$orderBy=courseNumber=ascnf&$skip=<n>&$top=100`
  (term ids 111 = 2025W, 112 = 2026S, 113 = 2026W); `teachingFunction` only `V` (`role_field_available = no`); "N.N."
  placeholders removed.
- **Job titles / staff directory:** Visitenkarte via `visitenkarte.dispatcher?pIdentityNrObf=<obfuscatedId>` (needs the
  `webnav.ini` cookie; academic titles only, never Senior Lecturer/Senior Artist); mdw institute websites crawled depth-1 and
  parsed for the title token immediately before a lecturer's name ("SenL.", "Sen.Art.", "Sen.Sc." appear only on some pages).
- **Coverage and caveats:** 21 978 LVs of the three terms all queried; 141 distinct BA/MA programmes with ≥1 core LV;
  9 671 BA/MA core LVs (KE/KG one-to-one lessons dominate). `role_field_available = no`. N_core = 89 (compulsory-only 72;
  incl. Lehramt/Diplom 105) is a clear **lower bound**: permanent non-professorial teachers are invisible in the public
  sources (310 of 427 sole teachers show degrees only), 1 642 LVs lack curriculum positions, mixed seminar types excluded.

## 18. Universität Mozarteum Salzburg (`moz`)

- **System / base URL:** MOZonline (CO 3), `https://mozonline.moz.ac.at/mozonline/` (not online.moz.ac.at).
- **Curricula and compulsory flag:** `wbStpPortfolio.wbStpList` (study-year ids 1827 = 2025/26, 1847 = 2026/27); legacy
  expanded tree `pl/ui/$ctx/wbstpcs.showSpoTree?…&pFilterType=20` (node kinds in the title attribute, LVs JS-loaded); per
  course `allCurriculumPositions` → `displayedType` and `subjectTypeDto` (Pflichtfach / Wahlpflichtfach / Wahlfach / Freies
  Wahlfach / Auflage); some LVs return HTTP 500 (broken curriculum version).
- **Course lists and lecturers:** `ee/rest/slc.tm.cp/student/courses?$filter=termId-eq=<termId>&$orderBy=courseNumber=ascnf&$skip=<n>&$top=100`
  (term ids 112 = 2025W, 113 = 2026S, 114 = 2026W); `teachingFunction` only `V` (`role_field_available = no`).
- **Job titles / staff directory:** Visitenkarte via `visitenkarte.dispatcher?pIdentityNrObf=<obfuscatedId>` (needs the
  `webnav.ini` cookie); university web directory `https://www.moz.ac.at/de/personen/<department>/<slug>` (786 pages from the
  sitemap) whose `dynamic-search:short-description` meta tag carries the function (Univ.-Prof. für …, Senior Lecturer,
  Senior Artist, Vertragslehrer:in, Lektor:in, Universitätsassistent:in).
- **Coverage and caveats:** three terms of courses downloaded and curriculum positions fetched per LV; final evaluation
  Final count 27.12.2026: N_core = 203 (compulsory-only 198); all single-lecturer courses fetched, about 7 % of multi-lecturer
  course records timed out server-side (they cannot change the headline). Lower bound: 83 sole lecturers without resolvable title.

## 19. Universität für Musik und darstellende Kunst Graz (`kug`)

- **System / base URL:** KUGonline (CO 3), `https://online.kug.ac.at/KUGonline/`.
- **Curricula and compulsory flag:** `wbStpPortfolio.wbStpList` (236 entries: BA 81, MA 94, Lehramt 4, Diplom 2,
  individual 3, Doktorat 2, Lehrgänge/other 50; study-year ids 1143 = 2025/26, 1163 = 2026/27); per course
  `allCurriculumPositions` → `displayedType` and `subjectTypeDto` (Pflichtfach → compulsory; Wahlpflichtfach →
  compulsory_elective; Wahlfach, Freies Wahlfach, Auflage → excluded).
- **Course lists and lecturers:** `ee/rest/slc.tm.cp/student/courses?$filter=termId-eq=<termId>&$orderBy=courseNumber=ascnf&$skip=<n>&$top=100`
  (term ids 125 = 2025W, 126 = 2026S, 127 = 2026W); `teachingFunction` only `V` (`role_field_available = no`).
- **Job titles / staff directory:** Visitenkarte via `visitenkarte.dispatcher?pIdentityNrObf=<obfuscatedId>` (needs the
  `webnav.ini` cookie); web directory `https://www.kug.ac.at/personen/<slug>` (1 181 pages from the persons sitemap, H1
  carries Univ.Prof./Ao.Univ.Prof./O.Univ.Prof./Univ.Doz./Ass.Prof. but no Senior Lecturer/Senior Artist marker); institute
  "Mitarbeiter*innen" pages likewise show no such marker.
- **Coverage and caveats:** all 43 202 LVs of the three terms queried for curriculum positions (6 server errors);
  176 distinct BA/MA programmes with ≥1 core LV; 17 214 BA/MA core LVs. `role_field_available = no`. N_core = 134
  (compulsory-only 133; incl. Lehramt/Diplom 140) is a **lower bound**: 314 of 465 sole teachers are classifiable only as
  "degree only / unknown" because no public source marks Senior Lecturer / Senior Artist / Vertragslehrer:innen.

## 20. Universität für künstlerische und industrielle Gestaltung Linz (`kunstuni-linz`)

- **System / base URL:** UFGonline (CO 3), `https://ufgonline.ufg.ac.at/ufg_online/` (ufgonline.ufg.at redirects).
- **Curricula and compulsory flag:** `wbStpPortfolio.wbStpList` (36 curricula: 9 BA, 11 MA, Diplom Bildende Kunst with 2
  Studienzweige, Lehramt Sekundarstufe BA/MA Cluster Mitte, Erweiterungsstudien, ULGs, PhD); per course
  `allCurriculumPositions` node-path labels "(… - Pflichtfach)" → compulsory, "(… - Wahlpflichtfach)" / "(Regelknoten -
  Fachwahl)" → compulsory_elective, "(… - Freies Wahlfach / Wahlfach)" → excluded; one MA (2021W) without labels classified by
  node names ("… Pflicht", "… Wahl", "Zentrales Künstlerisches Fach").
- **Course lists and lecturers:** `ee/rest/slc.tm.cp/student/courses?$filter=termId-eq=<termId>&$top=20&$skip=<n>` (term ids
  181 = 2025W, 182 = 2026S, 183 = 2026W; `$top` capped at 20); `teachingFunction` only `V`, which by the akbild check equals
  the Lehrende (in-charge) role (`role_field_available = yes, implicit`). ~4 100 of 7 344 course instances have no lecturer
  (mostly Lehramt courses mirrored from JKU / PH / KU Linz).
- **Job titles / staff directory:** `https://www.kunstuni-linz.at/universitaet/personen` — one page with all 843 persons as
  "Nachname, Vorname, Titel" with Verwendung prefix (Univ.-Prof., Sen.Art., Sen.Sc., Sen.Lect., Univ.-Ass., Ass.-Prof.,
  assoz.Prof.); ~60 department "Team / Lehrende" pages grouping persons under headings (Universitätsprofessor:in, Senior
  Artists / Senior Scientists, Senior Lecturers, Universitätsassistent:in, Lektorin/Lektor, Gastprofessor:in,
  Assistenzprofessor:in, sonstiges wissenschaftliches Personal, Allgemeines Universitätspersonal). CO Visitenkarten show
  degrees only.
- **Coverage and caveats:** all 36 curricula covered via the course→curriculum mapping (10 BA + 13 MA versions, Diplom,
  Lehramt; Erweiterungsstudien, ULGs, PhD excluded); 1 606 BA/MA core course×programme rows (218 with 2+ lecturers, 50
  without); 52 course instances without curriculum (HTTP 500). N_core = 67 (compulsory-only 31; incl. Diplom/Lehramt 84) is
  a **lower bound** (110 of 311 sole teachers unknown, 84 of them in no staff list; upper bound 177). Lehramt is essentially
  not measurable here (1 133 of 1 341 Lehramt rows have no lecturer in UFGonline).

## 21. Akademie der bildenden Künste Wien (`akbild`)

- **System / base URL:** AkademieOnline (CO 3), `https://campus.akbild.ac.at/akbild_online/`.
- **Curricula and compulsory flag:** `wbStpPortfolio.wbStpList` (25 curricula: 3 BA/MA, 5 Diplom incl. Studienzweige, 12
  Lehramt versions, 4 Erweiterungsstudien, 4 Doktorate); per course `allCurriculumPositions` node labels "(Prüfungsknoten -
  Pflichtfach)", "(Modulknoten - Wahlpflichtfach)", "(Modulknoten - Freies Wahlfach)". Diplom and the 2021 Lehramt curricula
  are labelled; **the three BA/MA curricula carry no label**, so they were classified from node names and the curriculum PDFs
  on akbild.ac.at (`/de/studium/studienrichtungen/architektur/…STUDIENPLAN….pdf`, Master in Critical Studies PDF): first-
  semester introductions → compulsory; Plattform/Projekt/Entwurfsmodul/Module I–V (choose within a Pflichtmodul) →
  compulsory_elective; Freie Wahlfächer and Masterarbeit → excluded.
- **Course lists and lecturers:** `ee/rest/slc.tm.cp/student/courses?$filter=termId-eq=<termId>&$top=20&$skip=<n>` (term ids
  136 = 2025W, 137 = 2026S, 138 = 2026W; `$top` capped at 20; `;curriculumVersionId-eq=<curriculumVersionId>` also works);
  `teachingFunction` only `V`. The akbild.ac.at course display distinguishes "Lehrende_r" from "Mitwirkende_r" and the REST
  list contains only the Lehrende_r → `role_field_available = yes (implicit)`.
- **Job titles / staff directory:** Plone staff directory
  `https://www.akbild.ac.at/de/universitaet/mitarbeiterinnen/mitarbeiter_innen/?collectionfilter=1&firstletter=<A–Z>&b_start:int=<n>`
  (631 persons; pagination via the link in the HTML) and surname search `…?collectionfilter=1&SearchableText=<surname>`;
  person pages `…/mitarbeiterinnen/<id>` (same id as the redirected CO Visitenkarte) show degrees, department and the
  person's courses with role. Name strings carry Univ.-Prof. / Ao.Univ.-Prof. / Ass.-Prof. / Doz. / Priv.-Doz. but **no
  marker** for Senior Artist / Senior Lecturer / Univ.-Ass. / Lektor:in.
- **Coverage and caveats:** only three BA/MA programmes (BA + MA Architektur, MA Critical Studies); all 2 005 course
  instances of the three terms harvested with curriculum positions; 134 BA/MA core course instances (128 with one lecturer).
  N_core = 25 (compulsory-only 7; incl. Diplom/Lehramt 44) is a **lower bound** (24 of 49 BA/MA sole teachers unknown
  because the directory shows no mid-level titles; upper bound 49).

## 22. Universität für Weiterbildung Krems (`donau-uni`)

- **System / base URL:** UWKonline (CO 3), `https://online.donau-uni.ac.at/DUKonline/` (root redirects there via
  meta-refresh; `uwk_online` and campus.donau-uni.ac.at do not exist).
- **Curricula and compulsory flag:** `wbStpPortfolio.wbStpList` (436 curricula, study-year id 1685 = 2026/27: 429
  Universitätslehrgänge, 5 Doktorate, 1 sonstiges Studium, **1 ordentliches Masterstudium** Psychotherapie); its tree
  `wbstpcs.showSpoTree?…&pStpStpNr=<curriculumVersionId>&pFilterType=20&pPageNr=<n>` shows only Modulknoten /
  Prüfungsknoten / Freies Wahlfach kinds, so compulsoriness was read from the curriculum text in the Mitteilungsblatt
  (index `https://www.donau-uni.ac.at/de/universitaet/organisation/mitteilungsblaetter.html`; MBL 30/2026 Nr. 137 =
  curriculum, MBL 4/2026 Nr. 04 = admission regulation for 2026/27); programme page
  `https://www.donau-uni.ac.at/de/studium/psychotherapie.html`.
- **Course lists and lecturers:** `ee/rest/slc.tm.cp/student/courses?$filter=termId-eq=<termId>&$top=100&$skip=<n>` (term
  ids 250 = 2025W, 251 = 2026S, 252 = 2026W); node → course via the `courseFilterResourceId` REST filter;
  `teachingFunction` only `V` (`role_field_available = no`).
- **Job titles / staff directory:** `visitenkarte.show_vcard?pPersonenId=<obfuscatedId>&pPersonenGruppe=3` (public, degrees
  only); donau-uni.ac.at staff pages not pursued.
- **Coverage and caveats:** the single ordentliche Master curriculum (first intake 2026W) has **0 courses attached** in all
  three terms (70 query nodes × 3 terms), and none of the 438 courses in the still-incomplete 2026W catalogue carries one of
  its course titles; all other programmes are § 56 UG Universitätslehrgänge and excluded by definition. N_core = 0 is exact
  for what UWKonline shows for 2025W–2026W; a re-run once the 2026W/2027S catalogue is complete may yield a small positive
  number. An indicative ULG-only sensitivity (477 distinct sole lecturers of non-seminar ULG courses, overwhelmingly without
  classifiable titles) is not a headline figure.

---

## Permanent-staff denominators (N_perm)

No public source publishes the number of permanently employed staff per university for 31.12.2025 (or 2024). The
denominators were therefore assembled from the following sources:

1. **unidata.gv.at** — BMFWF "Datawarehouse Hochschulbereich", catalogue
   `https://unidata.gv.at/auswertungskatalog/personal-ressourcen/personal/universitaeten` and
   `…/berichtswesen-monitoring/wissensbilanz/intellektuelles-vermögen-humankapital`. Reports are XLCubed Web workbooks at
   `https://reports.unidata.gv.at/AnaplanXLWeb/WebForm/ShowReport.aspx?rep=<reportGuid>.wbsql&toolbar=true`; they can be read
   without a browser via the ASP.NET postback and `POST /AnaplanXLWeb/WebServices/WorkbookService.svc/LoadAndRender`
   (`renderparts="3"` mandatory), with university slicers via `UpdateAndRender` (`ServerEvent=DimensionSlicerChanged`,
   member `[ALLG Universität].[Universität].&[<universityId>]`, ids 422–444). Reports used: Wissensbilanz Kennzahl 1.A.1
   Personal – Köpfe (`86715A97-4BCF-4642-905C-54201C0C3ADA`) and VZÄ (`DF00623B-A935-47E9-B7A2-D4D0420EAA35`), Stichtage
   31.12.2023/24/25; Personal nach Verwendung, 32 UHSBV-Anlage-9 codes, Köpfe + VZÄ 31.12.2022–2025
   (`1581AA25-A696-448D-9EAA-ECE876AEA41E`); national Kopfzahl/VZÄ reports; the Drittmittel gender report (the only public
   report with the attribute Beschäftigungsdauer befristet/unbefristet, for Verwendungen 24/25 only); Statistisches
   Taschenbuch Tab. 5.3 (Beschäftigungsverhältnisse Bund/Uni/KV, not befristet/unbefristet). The unidata open-data CSVs cover
   students only; the field catalogue is login-only.
2. **Wissensbilanzen 2025** of all 22 universities, `https://unidata.gv.at/assets/files/publications/Wissensbilanz-2025-<Universität>.pdf`
   (Kennzahl 1.A.1 = total headcounts/VZÄ 31.12.2025 by staff group; table 1.A.4 = professors by § 98 / § 99 category).
   None contains a befristet/unbefristet total. Individual universities' own Wissensbilanz PDFs (TU Graz, Innsbruck 2024,
   Vetmed 2024) were consulted for the same tables.
3. **Parliamentary answers:** **1744/AB, XXVII. GP, 24.06.2020**, Beilage zu Frage 2 — the last complete official table of
   every Verwendung incl. Allgemeines Personal, befristet vs unbefristet, per university, reference date 31.12.2019 (national
   check: Σ unbefristet 2019 = 22 969 = Beilage 3); **17115/AB, 29.03.2024** — permanent postdocs per university (1.9.2021 /
   1.10.2023) and lecture shares only. BMFWF Leistungsvereinbarungen 2025–27 overview (national statement: 64.4 % of
   university employees fixed-term; general staff 28.7 %, scientific ≈ 80 %). Statistisches Taschenbuch 2026, Tab. 5.1–5.4.
4. **IFG replies** to the information request of 27.11.2026 (Informationsfreiheitsgesetz), giving UHSBV-Anlage-9 permanent
   (unbefristet) scientific/artistic headcounts and VZÄ at 31.12.2025, scope Univ.-Prof. (codes 11, 85, 86, 87) / Assoz. +
   ao. Prof. (14, 82, 88) / other permanent scientific staff excluding Lektor:innen (17, 18), Drittmittel staff (24, 25),
   Ärzt:innen in Facharztausbildung (23) and student staff (30): Universität Graz and Kunstuniversität Linz (replies of
   21.12.2026); Medizinische Universität Innsbruck, Wirtschaftsuniversität Wien, TU Wien, Universität Wien, Universität
   Klagenfurt, Universität für Weiterbildung Krems, Universität Mozarteum Salzburg, Medizinische Universität Graz, JKU Linz,
   KUG Graz, Montanuniversität Leoben, Veterinärmedizinische Universität Wien, TU Graz (replies of 22.12.2026, from the
   respective Rektorat / Personal offices); Universität Salzburg (reply of 23.12.2026). Several replies additionally state the
   number of persons who taught ≥1 course in 2025/26. Still fully estimated: Universität Innsbruck, BOKU, Akademie der
   bildenden Künste (replies pending), Medizinische Universität Wien, mdw, Universität für angewandte Kunst (web-form
   submission only, not filed). A § 76 UG course-directory URL was named by Universität Graz in its reply of 21.12.2026.

**Estimation method** for the missing parts (general staff everywhere; scientific staff where no IFG reply exists):
permanent estimate = Σ over Anlage-9 Verwendungen of Köpfe 31.12.2025 (unidata) × the university's own unbefristet share of
that Verwendung at 31.12.2019 (1744/AB), national share where the university had nobody in that Verwendung in 2019; codes
88 and 83 mapped to the 2019 Assistenzprofessor/in code, 17 + 18 to Lektor/in, 24 + 25 to § 26/§ 27 staff. Validation against
the first four IFG replies (Uni Wien −2.7 %, Uni Graz +1.1 %, TU Wien −6.5 %, JKU −0.7 %) puts the estimate at roughly
±5–10 % for universities with a stable staff structure; art universities, Krems and the medical universities (large
clinical/Drittmittel shifts since 2019) are less reliable. A hard lower bound of permanent scientific staff is given by
Köpfe 31.12.2025 in Verwendungen 11 + 85 + 86 + 87 + 14 + 82 (96–100 % unbefristet nationally in 2019).

**Definitions.** UHSBV Anlage 9 (Beschäftigungsstatistik) reports every Beschäftigungsverhältnis at 31.12. with Verwendung
(codes 11–88), Beschäftigungsausmaß, Beschäftigungsverhältnis (Bund/Uni/KV) and Beschäftigungsdauer (befristet § 109 Abs 1 /
§ 109 Abs 2 / unbefristet); "bereinigte Kopfzahlen" count a person once per Verwendung, so per-Verwendung counts do not sum
to the university total. Wissensbilanz Kennzahl 1.A.1 aggregates the same data (Professor:innen = 11 + 12 + 81 + 85 + 86 +
87; Äquivalente = 14 + 82 + 88; wiss./künstl. MA = rest; Allgemeines Personal = 40–70); Köpfe exclude karenzierte and
ausgeschiedene persons, VZÄ exclude ausgeschiedene only. Beamte (Bund) are permanent by definition; code 12 (§ 99 Abs 1) is
100 % fixed-term; code 81 (§ 99 Abs 3) is one merged row; code 88 did not exist in 2019; TU Wien's unidata figures are
flagged "vorläufig" since 2019; Donau-Universität Krems restructured after 2019, so its 2019 shares are the least reliable.
