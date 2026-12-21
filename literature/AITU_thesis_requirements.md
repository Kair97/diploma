# AITU diploma thesis requirements (as found on 2026-12-07)

# PART 2 - AITU bachelor's diploma thesis/project requirements

## 2.0 Where the official documents are

The official AITU site links (from https://astanait.edu.kz/inc-academ, footer item "Internal documents") to a public Google Drive folder:
https://drive.google.com/drive/folders/1JnCVM1ktriUrk3ZdfoEcc-7YXIaUeFGl

Sub-folder "Academic policy and appendices" (English) - https://drive.google.com/drive/folders/1BPAvmIK4hMECdOwXazDqyeWHLk9GvfOE - contains the Academic Policy and 24 numbered appendices. I read the text of these four (English versions) plus one Russian instruction:

| # | Document | Code / edition / approval (as printed in the file) | Link |
|---|---|---|---|
| App. 19 | Methodological Guidelines for the Completion of Diploma Theses and Diploma Projects of "Astana IT University" LLP | ДП-AITU-19, Edition 2, Academic Council Minutes No. 9, 23 May 2025 | https://drive.google.com/file/d/1LqZm37thAAoEnr2Bf4LvajYI6M2zlpSC/view |
| App. 18 | Rules for Conducting the Final Assessment of Students | ДП-AITU-08, Edition 4, Academic Council Minutes No. 1, 28 Aug 2025 | https://drive.google.com/file/d/1uMOEfz1I-zeHmqnlKVoeyqaJHvK8l2N1/view |
| App. 22 | Regulations on Plagiarism Screening (Check) of Written Work | header ДП-AITU-10, Version 3, Academic Council Minutes No. 2, 3 Sept 2026 (page footers say ДП-AITU-08 - internal inconsistency in the file) | https://drive.google.com/file/d/1hf61zHOOz91UWRZf3TOA2O_58iVC38t7/view |
| App. 3 | Rules of Academic Integrity | ДП-AITU-05, Edition 6, Academic Council Minutes No. 2, 3 Sept 2026 | https://drive.google.com/file/d/1450Jmd1UMraaQePF7Cw3M3eC5MeJXxeZ/view |
| "26" | Инструкция по критериям оценивания дипломных работ/проектов (RU) | approved by Учебно-методический совет, Protocol No. 2, 24 Oct 2025 | https://drive.google.com/file/d/1uJWcecc5IgwWj_10pfpkft4rWVpb1cms/view |

Russian versions of the same appendices: https://drive.google.com/drive/folders/1waVOEqbqWHdWyota4B4Txsd_4CbkLsK4 (e.g. "19 Методические указания к выполнению дипломных работ и дипломных проектов"). An older 2022 edition of the guidelines (FA-AITU-19, "Nur-Sultan, 2022") sits in the "Register of regulatory documents" folder; its content on structure/volume/LaTeX is essentially the same.

Not read: the Academic Policy main text (file "0 Academic Policy ENGLISH"), the Kazakh versions, the startup-project guidelines (App. 20).

## 2.1 CONFIRMED official AITU rules (from the documents above)

**Type of work (Guidelines cl. 2-3).** Diploma *project* = practical problem, prototype of a system/device/technology/business project with explanatory report. Diploma *thesis* = research problem, written as a scientific research report with extensive literature review, hypothesis, methodology, experiment design and/or formal proof, conclusions and limitations. (An "algorithms: development and analysis" topic fits the *thesis* form; the form is fixed with the topic.)

**Team and topic (cl. 6-12).** Individually or in a team; no more than three students per topic, one common supervisor (cl. 10.1). Topic application is submitted "indicating the topic in three languages" with the supervisor's signature. Topic lists approved by 30 September, available to students by 1 November; topics/supervisors fixed by Rector's order before the end of the first trimester of the final year. Title must name the object of study and the expected outcome/artifact. Topic may be changed no later than 3 months before defense.

**Required structure (cl. 30).** Exactly these elements, in this order:
1. Cover Page; 2. Title Page; 3. Abstract; 4. Table of Contents; 5. Introduction; 6. Main Body; 7. Conclusion; 8. List of References; 9. Appendices (if necessary).
- The guidelines do **not** list "normative references", "definitions" or "designations and abbreviations" sections, and do **not** require the abstract in three languages (only the *topic* is given in three languages on the application form). These GOST-style elements are generic Kazakhstan practice, not an AITU requirement.

**Volume (cl. 29, 33, 35, 37).** Recommended: diploma **thesis 30-40 pages**, diploma **project 40-50 pages**, excluding appendices. Abstract: no more than one A4 page (purpose, work done, results). Introduction: no more than three A4 pages (purpose, objectives, subject and methods, theoretical/methodological basis, state of the problem, ends with the structure of the work). Conclusion: 2-3 A4 pages. Main body of a thesis: two or three chapters (theoretical + practical).

**Mandatory content for ICT programmes (cl. 23).** (a) description of the algorithm / architectural model and its operating environment as diagrams (UML, Petri nets, etc.) or systems of mathematical equations; (b) results of code testing or computational experiments, with evaluation against the problem statement, or formal verification (proof of properties, possibly as theorems/lemmas).

**References (cl. 28, 38).** At least **20** references; no more than **30%** may be online sources; must include academic works (books, textbooks, dissertations, journal articles, conference proceedings). Only sources actually cited in the text go in the list. All sources of ideas, data, code (external libraries), images must be cited.
- **Citation style: not specified** in the guidelines (no mention of IEEE, APA or GOST). It is determined by the approved LaTeX template.

**Formatting (section 6, cl. 42-47).** The thesis **must be prepared in LaTeX using the approved template**. Nothing may extend beyond the template margins. Formulas, notation, lists and tables must be typeset in TeX (not inserted as images). Figures/diagrams/graphs stored in a separate folder in vector format (e.g. .eps). The LaTeX project is submitted to the Department of Educational Programs with the supervisor's feedback and is accepted only if it compiles to PDF on the staff member's computer.
- Font, size, line spacing and margins are **not stated numerically** in the guidelines - they are whatever the approved LaTeX template sets. I did not locate the template itself (it is presumably distributed by the School / on the LMS).
- **Language of the thesis: not stated** in the guidelines (AITU bachelor programmes are taught in English).

**Plagiarism check (Plagiarism Regulations cl. 3, 6, 13-15; Guidelines cl. 41; Final Assessment Rules cl. 28, 30, 69).** System: **StrikePlagiarism**. Thresholds for graduation theses/projects: **Similarity Coefficient 1 <= 30%, Similarity Coefficient 2 <= 5%, Originality Coefficient >= 70%**. (Course written work: SC1 <= 40%, SC2 <= 5%, OC >= 60%; master's: SC1 <= 20%, SC2 <= 5%, OC >= 80%.) The student uploads the work to the LMS; supervisor/coordinator ensures screening within 5 working days. The same work may be submitted **no more than 2 times**; work that fails is not admitted to defense. Appeal within 1 day to the Appeals Committee. A plagiarism-check certificate is a mandatory defense document.

**AI policy (Rules of Academic Integrity, Ed. 6, cl. 7-8 and violation categories; Plagiarism Regulations cl. 6).**
- AI use "is permitted only within the limits established by the course syllabus, assignment, course policy, and internal regulatory documents"; "Any use of AI must be open and transparent" - the user must indicate the fact of use, the tool, and the purpose, nature and scope of use.
- Listed violations include presenting a graduation thesis/diploma project "entirely or partially completed by a third party or created using AI systems without disclosing the fact of such use", using AI without explicit permission and without indicating its nature and scope, and using AI to gain an unfair advantage.
- Plagiarism software is also applied to detect AI-generated content. The Plagiarism Regulations state that additional metrics (e.g. AI-content share) "shall apply only if they are specified in working curricula (syllabuses) or other internal regulatory documents". The phrase "the use of artificial intelligence is permitted up to a limit of 15%" appears attached to the *textbooks/study guides* bullet; **no explicit AI-percentage limit for bachelor diploma theses is stated** in the documents I read. The diploma guidelines themselves (May 2025) do not mention AI at all.
- Practical consequence: AI assistance is allowed only if disclosed (tool, purpose, scope); undisclosed use is an integrity violation. Ask the supervisor/School whether a numeric AI-content limit applies to the current cohort.

**Pre-defense and defense (Final Assessment Rules cl. 17-40, 63-85; Criteria Instruction).**
- Final attestation = writing and defending a diploma thesis/project, or (only on listed grounds) a comprehensive exam.
- Two stages: preliminary defense at the School, then defense before the Commission. Pre-defense is held **4 weeks before the defense**; presentation time 7 min (1 student) / 10 min (2) / 12 min (3) per the Criteria Instruction (the Rules say 8-10 min). One repeat pre-defense allowed, no later than 10 days before the defense.
- Pre-defense materials: full text formatted per the Guidelines, PDF uploaded to AITU cloud, presentation, supervisor's review, reviewer's review, plagiarism report.
- Pre-defense criteria weights: structure/content compliance 20%, topic coverage 20%, theoretical part 20%, practical part 30%, presentation 10%.
- Defense documents (no later than 3 working days before): admission order, supervisor's review with "admitted / not admitted to defense", external reviewer's review with a letter grade, plagiarism certificate. A negative supervisor conclusion blocks the defense; a negative reviewer conclusion does not.
- Reviewer: external specialist with relevant higher education/degree or >= 3 years of relevant experience.
- Defense: public; student's report 10-15 min (Guidelines cl. 50) / no more than 15 min (Rules cl. 78); total "generally not more than 30 minutes per student" (Guidelines cl. 49) vs "shall not exceed 50 minutes per presenter" (Rules cl. 77) - the two documents differ.
- Defense criteria weights: content 35%, methods and practical implementation 30%, presentation 15%, answers to questions 10%, supervisor's and reviewer's reviews 10%. Team work needs a Contribution Matrix (percent participation per student, summing to 100%); grades are individual.
- Appeal: by 12:00 (Guidelines) / 13:00 (Rules) of the next working day.
- If results are implemented in an organisation, a signed and stamped implementation act is submitted at the defense.
- No publication requirement for bachelor's theses was found (articles/certificates are optional "additional documents").

## 2.2 Generic Kazakhstan practice (NOT confirmed as AITU rules)

- National framework that AITU's own regulations cite: Model Rules for higher education organisations (Order of MES RK No. 595, 30/31 Oct 2018, https://adilet.zan.kz/eng/docs/V1800017657) and the State Compulsory Standard of Higher and Postgraduate Education (Order of MSHE RK No. 2, 20 July 2022). These require final attestation by diploma work/project or comprehensive exam and a plagiarism check, but leave structure, formatting and thresholds to each university. I did not read the full current text of either order.
- Many Kazakh universities (e.g. Satbayev University ST KazNRTU 09-2023, KSTU MI V-07-2022, EKTU) use the GOST 7.32-style structure: title page, assignment, annotation in Kazakh/Russian/English, contents, normative references, definitions, designations and abbreviations, introduction, main part, conclusion, list of references, appendices; Times New Roman 14 pt, single or 1.5 spacing, margins about 30/10-15/20/20 mm; GOST 7.1 / GOST R 7.0.5 bibliographic style; 50-70+ pages. **None of this appears in AITU's guidelines**, which instead prescribe a 9-element structure, 30-40/40-50 pages and a LaTeX template.
- Originality thresholds differ by university (e.g. reports of 75% at Al-Farabi KazNU); AITU's is 70% originality for graduation works.
- Ministry position on AI (news reports of a February 2026 MSHE explanation, e.g. https://informburo.kz/novosti/mozno-li-studentam-ispolzovat-ii-pri-napisanii-diplomnyx-rabot-otvet-ministra-nauki): no blanket ban; liability arises for academic-integrity violations, not for AI use as such; concrete rules are set by each university. I saw only press coverage, not the official text.
- Other AITU-related but non-binding mentions: an IAAR accreditation report states AITU checks all graduation works for plagiarism (the search snippet mentioned Turnitin, while the current AITU regulation names StrikePlagiarism - the regulation prevails); the AITU scientific journal requires >= 80% originality for articles (journal policy, not thesis policy).

## 2.3 What was NOT found / open questions for the supervisor

1. The approved **LaTeX template** itself (and therefore exact font, size, spacing, margins, heading and caption style, citation style). Get it from the School / LMS.
2. An explicit **citation style** (IEEE vs APA vs GOST) - not in the guidelines; the template's bibliography style decides.
3. An explicit **language** requirement and any requirement for a **three-language abstract** - neither is in the guidelines; confirm with the School.
4. Any numeric **AI-content limit** for bachelor theses - not stated in the documents read.
5. Document versions change: the plagiarism and integrity rules read here are dated 3 Sept 2026; the Criteria Instruction (Oct 2025) still references an earlier plagiarism regulation of 27 Feb 2025. Re-check the Drive folder before submission.
