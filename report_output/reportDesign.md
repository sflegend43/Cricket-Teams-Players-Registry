# SRS Design & Architectural Blueprint: Cricket Team & Player Registry System
**Document Title:** Report Design System & Specification Blueprint  
**System Designation:** Cricket Team & Player Registry System (Branded as *"CricketStats Pro"*)  
**Academic Context:** Department of Computer Science, University of Engineering and Technology (UET) Lahore, New Campus  
**Target Output:** `report_output/Cricket_Registry_SRS_Template.docx` (~41 Pages) & `report_output/Cricket_Registry_SRS_Template_preview.pdf`  
**Baseline Reference:** Sports Car Showroom Management System SRS Report (41 Page Images)

---

## 1. Page-by-Page Map: Reference Prototype vs. Cricket Registry Equivalent

The following table provides the exhaustive 1-to-1 mapping between each page of the reference report (*Sports Car Showroom Management System*) and the corresponding section of the *Cricket Team & Player Registry System* SRS Template.

| Page # | Page Type | Reference Exact Heading & Content | Cricket Registry Equivalent Heading | Cricket Registry Architectural Scope & Contents |
|---|---|---|---|---|
| **01** | Cover Page | "Semester Project", "(Sports Car Showroom Management System)", UET Logo, "Submitted by:" (3 students), "Submitted to: Mr. Zeeshan Ramzan", "Department of Computer Science / University of Engineering and Technology / New Campus", "Page 1" | Semester Project: (Cricket Team & Player Registry System) | Official cover page with double-line border, UET crest, exact student block (Saim Farooq 2025-CS-659, Rehan Asif 2025-CS-658), instructor block (Mr. Zeeshan Ramzan), Department of Computer Science, UET Lahore, New Campus, October 2026. |
| **02** | Table of Contents | "Content" (TOC Part 1: List of figures, Main report section, 1. Abstract, 2. Introduction, 3. Vision, 4. Problem Statement, 5. Objectives, 6. Scope, 7. Tools and Technology, 8. System Design, 9. Related Work, 10. Team Members & individual tasks, 11. Timeline, 12. Data gathering approach) | Content (Table of Contents - Part 1) | Auto-updating Word TOC field covering Front Matter, Section 1: Abstract through Section 12: Data Gathering Approach with page leaders. |
| **03** | Table of Contents | "Content" (TOC Part 2: Requirements, 1.1 Functional Requirements, 1.2 Non-functional Requirements, 1.3 Business Requirements, 1.4 Business Rules, 1.5 User Requirements, 1.6 External Interface, 1.7 Physical Requirements, 1.8 Development Constraints, Design Specifications, 2.1 Wireframes, 2.2 Use cases, 2.3 User Stories, 2.4 Storyboards, References) | Content (Table of Contents - Part 2) | TOC continuation covering Requirements (1.1 to 1.8), Design Specifications (2.1 Wireframes, 2.2 Use Cases, 2.3 User Stories, 2.4 Storyboards), Verification & References. |
| **04** | List of Figures & Tables | "List of figures and tables" (Tables 1-16, Figures 1-9) | List of Tables & List of Figures | Automated Word `TOC \c "Table"` and `TOC \c "Figure"` field blocks capturing all 26 tables and 17 figures. |
| **05** | Main Report Body | Main Report Section: 1. Abstract, 2. Introduction | 1. Abstract & 2. Introduction | Abstract: 250-word structured guide with 5 explicit parts (Background, Problem, Available Solutions, Our Solution, Advantages/Applications). Section 2: Introduction to CricketStats Pro multi-role digital registry. |
| **06** | Main Report Body | 3. Vision, 4. Problem Statement, 5. Objectives | 3. Vision, 4. Problem Statement, 5. Objectives | Section 3: Digital modernization vision. Section 4: Squad opacity, illegal lineups, and manual fragmentation problem statement. Section 5: Seven actionable technical objectives. |
| **07** | Main Report Body | 6. Scope | 6. Scope | Explicit In-Scope registry capabilities vs. Out-of-Scope boundaries (no live scoring, rankings, ball-by-ball commentary, ticketing, email delivery). |
| **08** | Main Report Body | 7. Tools and Technology, 8. System Design | 7. Tools and Technology, 8. System Design | Section 7: Python 3.14, Flask 3.1.2, SQLite 3.50.4 (WAL mode), ES6+ Vanilla JS, Pillow 13.0.0, Playwright, pytest 9.1.1. Section 8: Three-tier physical architecture and 15-table relational schema. |
| **09** | Main Report Body | 9. Related Work, 10. Team Members & Individual Tasks, 11. Timeline | 9. Related Work, 10. Team Members & Individual Tasks, 11. Timeline | Section 9: Comparison with ESPNcricinfo, ICC Portal, Cricbuzz. Section 10: Task matrix for Saim Farooq and Rehan Asif. Section 11: 8-week developmental milestone roadmap. |
| **10** | Main Report Body | 12. Data Gathering Approach | 12. Data Gathering Approach | Section 12: Ingestion methodology, official ICC board data structures, seed scripts, and manual admin curation. |
| **11** | Requirements | Requirements: 1.1 Functional Requirements (Admin: Table 1) | Requirements: 1.1 Functional Requirements (Table 1: Admin Subsystem, Table 2: Team Manager Subsystem) | Main chapter heading. Table 1: FR-03-01 to FR-03-06 (Admin Subsystem). Table 2: FR-02-01 to FR-02-05 (Manager Subsystem). |
| **12** | Requirements | 1.1 Functional Requirements (Customer: Table 2), 1.2 Non-functional Requirements (Security, Performance, Availability, Reliability, Usability) | 1.1 Functional Requirements (Table 3: Fan Subsystem) & 1.2 Non-Functional Requirements (Part 1) | Table 3: FR-01-01 to FR-01-06 (Fan Subsystem). Section 1.2: NFR-01 (Performance), NFR-02 (Reliability), NFR-03 (Security), NFR-04 (Usability), NFR-05 (Maintainability). |
| **13** | Requirements | 1.2 Non-functional Requirements (Scalability, Maintainability) | 1.2 Non-Functional Requirements (Part 2) | NFR-06 (Portability), NFR-07 (Scalability & Storage Capacity). |
| **14** | Requirements | 1.3 Business Requirements (Bullets 1 to 6) | 1.3 Business Requirements | BR-01 to BR-06: Centralized ledger, multi-role governance, public visibility, cryptographic onboarding, squad lock integrity, offline portability. |
| **15** | Requirements | 1.4 Business Rules (1 to 6), 1.5 User Requirements | 1.4 Business Rules & 1.5 User Requirements | RULE-001 to RULE-013: 11-25 squad limits, mandatory wicket-keeper, trigger locking, single franchise tenancy, 72-hour invite expiry. Section 1.5: User class behavioral expectations. |
| **16** | Requirements | 1.6 External Interface, 1.7 Physical Requirements, 1.8 Development Constraints | 1.6 External Interface, 1.7 Physical Requirements, 1.8 Development Constraints | Section 1.6: UI, REST API, SQLite WAL, external CDN fallback. Section 1.7: Hardware, OS, runtime specs. Section 1.8: Embedded zero-daemon constraints, pure WSGI, local token storage. |
| **17** | Design Specifications | Design Specifications: 2.1 Wireframes (Home: Figure 1 + Table 3 Elements) | Design Specifications: 2.1 Wireframes (Figure 1: WIRE-001 Landing Portal + Table 4 Elements) | Chapter heading. Figure 1: Landing page screenshot frame + Table 4: Landing page element-role interaction matrix. |
| **18** | Design Specifications | Login Page (Figure 2 + Table 4 Elements) | Figure 2: WIRE-002 User Login + Table 5 Elements | Figure 2: Login card screenshot frame + Table 5: Login element interactions. |
| **19** | Design Specifications | Register Page (Figure 3 + Table 5 Elements) | Figure 3: WIRE-003 Fan Registration + Table 6 Elements | Figure 3: Signup card screenshot frame + Table 6: Fan signup element interactions. |
| **20** | Design Specifications | Car_list Page (Figure 4 + Table 6 Elements) | Figure 4: WIRE-004 Manager Registration + Table 7 Elements | Figure 4: Manager token onboarding screenshot frame + Table 7: Manager onboarding element interactions. |
| **21** | Design Specifications | Car Details Page (Figure 5 + Table 7 Elements) | Figure 5: WIRE-005 Fan Dashboard + Table 8 Elements | Figure 5: Dashboard portal screenshot frame + Table 8: Dashboard element interactions. |
| **22** | Design Specifications | Order Details Page (Figure 6 + Table 8 Elements) | Figure 6: WIRE-006 Teams Directory + Table 9 Elements | Figure 6: National teams grid screenshot frame + Table 9: Teams directory element interactions. |
| **23** | Design Specifications | Buy Confirmation Page (Figure 7 + Table 9 Elements) | Figure 7: WIRE-007 Team Roster View + Table 10 Elements | Figure 7: Roster explorer screenshot frame + Table 10: Roster element interactions. |
| **24** | Design Specifications | Admin Panel Page (Figure 8 + Table 10 Elements) | Figure 8: WIRE-008 Players Registry + Table 11 Elements | Figure 8: Global players catalog screenshot frame + Table 11: Players registry element interactions. |
| **25** | Design Specifications | Add New Car Page (Figure 9 + Table 11 Elements) | Figure 9: WIRE-009 Tournament Series Hub + Table 12 Elements | Figure 9: Tournament series grid screenshot frame + Table 12: Series element interactions. |
| **26** | Design Specifications | Edit Car List Page (Figure 10 + Table 12 Elements) | Figure 10: WIRE-010 Squad Selector Modal + Table 13 Elements | Figure 10: Split-screen squad selector screenshot frame + Table 13: Squad selector element interactions. |
| **27** | Design Specifications | Edit Car Page (Figure 11 + Table 13 Elements) | Figure 11: WIRE-011 Squad View Modal + Table 14 Elements | Figure 11: Read-only squad inspection modal screenshot frame + Table 14: Squad view element interactions. |
| **28** | Design Specifications | Delete Car List Page (Figure 12 + Table 14 Elements) | Figure 12: WIRE-012 Admin Console + Table 15 Elements | Figure 12: Admin multi-tab console screenshot frame + Table 15: Admin console element interactions. |
| **29** | Design Specifications | Wireframes Continued (Supplementary) | Figures 13 & 14: WIRE-013 Profile & WIRE-014 Mobile Drawer + Tables 16 & 17 | Figure 13: User Profile screenshot frame + Table 16. Figure 14: Mobile Navigation Drawer screenshot frame + Table 17. |
| **30** | Design Specifications | 2.2 Use Cases (Admin Login: Table 15) | 2.2 Use Cases (UC-01: Fan Registration & Auth - Table 18) | Section heading. Table 18: UC-01 2-column Actor/System specification table. |
| **31** | Design Specifications | Add Car (Table 16) | UC-02: Public Player Registry Exploration (Table 19) | Table 19: UC-02 2-column Actor/System specification table. |
| **32** | Design Specifications | Edit Car (Table 17) | UC-03: Team Manager Invitation & Onboarding (Table 20) | Table 20: UC-03 2-column Actor/System specification table. |
| **33** | Design Specifications | Delete Car (Table 18) | UC-04: Tournament Squad Drafting (Table 21) | Table 21: UC-04 2-column Actor/System specification table. |
| **34** | Design Specifications | User Login (Table 19) | UC-05: Tournament Squad Finalization & Lock (Table 22) | Table 22: UC-05 2-column Actor/System specification table. |
| **35** | Design Specifications | Register Account (Table 20) | UC-06: National Franchise Lifecycle (Table 23) | Table 23: UC-06 2-column Actor/System specification table. |
| **36** | Design Specifications | View Car List (Table 21) | UC-07: Player Registration & Photo Upload (Table 24) | Table 24: UC-07 2-column Actor/System specification table. |
| **37** | Design Specifications | View Car Details (Table 22) & Buy Car (Table 23) | UC-08: Tournament Series Setup (Table 25) & UC-09: Manager Revocation (Table 26) | Tables 25 & 26: UC-08 and UC-09 2-column Actor/System specification tables. |
| **38** | Design Specifications | 2.3 User Stories (Admin bullets & Customer bullets) | 2.3 User Stories & Acceptance Criteria | Section heading. 20 User Stories (US-01 to US-20) grouped by role: Fan (US-01 to US-09), Manager (US-10 to US-15), Admin (US-16 to US-20) with criteria. |
| **39** | Design Specifications | 2.4 Storyboards (Admin: Figure 13) | 2.4 Storyboards (Figure 15: SB-01 Fan Storyboard & Figure 16: SB-02 Manager Storyboard) | Section heading. Figure 15: Fan discovery and inspection flow. Figure 16: Manager onboarding and squad lock flow. |
| **40** | Design Specifications | Customer Storyboard (Figure 14) | 2.4 Storyboards Continued (Figure 17: SB-03 Admin Governance Storyboard) | Figure 17: Administrator tournament setup and franchise governance flow. |
| **41** | References | References (3 Citations) | References & Verification Register | Section heading. 7 Academic and standard citations (IEEE Std 830-1998, ISO/IEC/IEEE 29148, NIST SP 800-63B, OWASP, Flask, SQLite WAL, MCC Laws). Plus Verification & Pytest Test Summary (17 cases: 16 passed, 1 skipped). |

---

## 2. Complete Numbered Outline of the Final Report

```text
COVER PAGE: Semester Project - (Cricket Team & Player Registry System)
CONTENT (Table of Contents - Part 1)
CONTENT (Table of Contents - Part 2)
LIST OF TABLES AND FIGURES
MAIN REPORT SECTION
1. Abstract (5-Part Word-Budgeted Guide)
2. Introduction
   2.1 System Purpose
   2.2 Document Conventions
   2.3 Intended Audience
   2.4 Project Scope
   2.5 Core Modules
3. Vision
4. Problem Statement
5. Objectives
6. Scope
   6.1 Functional Capabilities In-Scope
   6.2 Out-of-Scope System Boundaries
7. Tools and Technology
   7.1 Presentation Tier
   7.2 Application Tier
   7.3 Persistence Tier
   7.4 Quality Assurance & Tooling
8. System Design
   8.1 Physical Three-Tier Architecture
   8.2 Database Architecture & Relational Entities (15 Tables)
9. Related Work
10. Team Members & Individual Tasks
11. Timeline
12. Data Gathering Approach
REQUIREMENTS
1.1 Functional Requirements
   Table 1: Administrator Subsystem Functional Requirements (FR-03-01 to FR-03-06)
   Table 2: Team Manager Subsystem Functional Requirements (FR-02-01 to FR-02-05)
   Table 3: Fan Subsystem Functional Requirements (FR-01-01 to FR-01-06)
1.2 Non-Functional Requirements
   1.2.1 Performance Requirements (NFR-01)
   1.2.2 Reliability & Fault Tolerance (NFR-02)
   1.2.3 Security & Cryptographic Safeguards (NFR-03)
   1.2.4 Usability & Human Interface Constraints (NFR-04)
   1.2.5 Maintainability & Modularity (NFR-05)
   1.2.6 Portability & Operating Environment (NFR-06)
   1.2.7 Scalability & Volumetric Boundaries (NFR-07)
1.3 Business Requirements (BR-01 to BR-06)
1.4 Business Rules (RULE-001 to RULE-013)
1.5 User Requirements
1.6 External Interface Requirements
   1.6.1 User Interface Constraints
   1.6.2 Database Engine Interface
   1.6.3 Network & API Interface
1.7 Physical Requirements
1.8 Development Constraints
DESIGN SPECIFICATIONS
2.1 Wireframes
   Figure 1: WIRE-001 Landing Portal & Table 4: Landing Page Element Table
   Figure 2: WIRE-002 User Login Screen & Table 5: Login Page Element Table
   Figure 3: WIRE-003 Fan Registration Screen & Table 6: Fan Registration Element Table
   Figure 4: WIRE-004 Manager Token Onboarding & Table 7: Manager Registration Element Table
   Figure 5: WIRE-005 Fan Portal Dashboard & Table 8: Fan Dashboard Element Table
   Figure 6: WIRE-006 National Franchises Directory & Table 9: Teams Directory Element Table
   Figure 7: WIRE-007 Team Roster Explorer & Table 10: Team Roster Element Table
   Figure 8: WIRE-008 Global Player Registry & Table 11: Players Registry Element Table
   Figure 9: WIRE-009 Tournament Series Hub & Table 12: Tournament Series Element Table
   Figure 10: WIRE-010 Split-Screen Squad Selector Modal & Table 13: Squad Selector Element Table
   Figure 11: WIRE-011 Official Squad Inspection Modal & Table 14: Squad View Element Table
   Figure 12: WIRE-012 Administrative Control Center & Table 15: Admin Console Element Table
   Figure 13: WIRE-013 User Profile & Account Settings & Table 16: Profile Settings Element Table
   Figure 14: WIRE-014 Mobile Responsive Navigation Drawer & Table 17: Mobile Drawer Element Table
2.2 Use Cases
   Table 18: UC-01 Fan Registration & Authentication Use Case
   Table 19: UC-02 Public Player Registry Exploration Use Case
   Table 20: UC-03 Team Manager Cryptographic Invitation & Onboarding Use Case
   Table 21: UC-04 Tournament Squad Drafting (Save as Draft) Use Case
   Table 22: UC-05 Tournament Squad Finalization & Lock Use Case
   Table 23: UC-06 National Franchise Lifecycle Management Use Case
   Table 24: UC-07 Player Profile Registration & Portrait Upload Use Case
   Table 25: UC-08 Tournament Series Setup & Enrollment Use Case
   Table 26: UC-09 Manager Revocation & Franchise Vacation Use Case
2.3 User Stories & Acceptance Criteria (US-01 to US-20)
2.4 Storyboards
   Figure 15: SB-01 Fan Discovery & Squad Inspection Storyboard
   Figure 16: SB-02 Manager Team Onboarding & Squad Finalization Storyboard
   Figure 17: SB-03 Administrator League Setup & Governance Storyboard
REFERENCES & VERIFICATION
References (Ref 1 to Ref 7)
Verification & Quality Assurance Summary (17 Pytest Test Cases: 16 Passed, 1 Skipped)
Discrepancy & Defect Register (GAP-001 to GAP-008)
```

---

## 3. Design System Tokens & Typography

To ensure exact visual correspondence with the academic reference document, the template enforces the following formatting parameters:

### 3.1 Page Setup & Margins
- **Paper Size:** Standard A4 (210 mm × 297 mm / 8.27 in × 11.69 in / 11,906 twips × 16,838 twips).
- **Margins:** Top: 1.0 in (1440 twips), Bottom: 1.0 in (1440 twips), Left: 1.0 in (1440 twips), Right: 1.0 in (1440 twips).
- **Page Border:** Full-page double-line border (`w:val="double"`, `w:sz="12"` / 1.5 pt, `w:space="24"`, color `#000000`) enclosing every page.

### 3.2 Typography & Styles
- **Primary Font Family:** Times New Roman across all body text, headings, captions, and tables.
- **Document Title (Cover):** 24pt, Bold, Centered, Black (`#000000`), 12pt space after.
- **Cover Headings / Subtitles:** 16pt, Bold, Centered, Black.
- **Chapter / Level 1 Headings:** 18pt–20pt, Bold, Centered or Left-aligned as per reference, 12pt space before, 6pt space after.
- **Level 2 Headings (e.g., 1.1, 2.1):** 14pt, Bold, Left-aligned, 10pt space before, 4pt space after.
- **Level 3 Headings (e.g., 1.2.1, WIRE-001):** 12pt, Bold, Left-aligned, 6pt space before, 2pt space after.
- **Body Text:** 11pt–12pt, Regular, Justified or Left-aligned, 1.15 line spacing, 4pt–6pt space after.
- **Table Cell Text:** 10pt–10.5pt, Regular, Left-aligned or Centered, 1.05 line spacing, 2pt cell padding top/bottom.
- **Table Headers:** 10.5pt–11pt, Bold, Centered, Shaded background `#F2F4F7` or `#E5E7EB`.
- **Captions (`Table X : ...`, `Figure Y : ...`):** 11pt, Bold, Centered, 4pt before, 6pt after.

### 3.3 Shading, Colors & Placeholders
- **Student Text Placeholder Style:**
  - Font: Times New Roman, 10.5pt, Italic.
  - Text Color: Slate Grey (`#374151`).
  - Paragraph Shading: Light Neutral Tint (`#F3F4F6` or `#F9FAFB`).
  - Text Template: `[STUDENT TO WRITE: <Detailed instructions of what must be documented here>]`
- **Writing Hint Style:**
  - Font: Times New Roman, 9.5pt, Italic.
  - Text Color: Muted Dark Neutral (`#4B5563`).
  - Prefix: `Writing hint: <1-3 verified technical facts, DDL/API references, spec chapter citations>`
- **Screenshot Placeholder Frame:**
  - Frame Format: Single rectangular bordered box (`w:val="single"`, `w:sz="8"` / 1pt, color `#9CA3AF`).
  - Dimensions: Height ~3.0 to 3.5 inches, Width ~6.0 inches (exact wireframe frame size).
  - Background Tint: Very Light Grey (`#F9FAFB`).
  - Centered Text: `[INSERT SCREENSHOT: Figure X - <Screen/Modal Name, User Role to Log In As, Specific System State to Capture>]` (10.5pt Bold Italic, `#4B5563`).

### 3.4 Header, Footer & Pagination
- **Header:** Suppressed or blank matching reference format.
- **Footer:** Right-aligned text: `Page ` followed by a native Word `PAGE` field code (`w:instrText="PAGE"`).
- **Pagination Scheme:** Continuous Arabic numbering `1, 2, 3, ... 41` from the Cover Page through the References page, exactly duplicating the reference report.

---

## 4. Cover Page & Front Matter Specification

### 4.1 Cover Page Layout (Page 1)
```text
+-------------------------------------------------------------------------+
|                                                                         |
|                            Semester Project                             |
|                                                                         |
|               (Cricket Team & Player Registry System)                   |
|                                                                         |
|                       [ OFFICIAL UET CREST LOGO ]                       |
|                                                                         |
|                                                                         |
|        Submitted by:                                                    |
|        Saim Farooq                    2025-CS-659                       |
|        Rehan Asif                     2025-CS-658                       |
|                                                                         |
|                                                                         |
|        Submitted to:                                                    |
|        Mr. Zeeshan Ramzan                                               |
|                                                                         |
|        Department of Computer Science                                   |
|        University of Engineering and Technology                         |
|        New Campus                                                       |
|                                                                         |
|                                                          Page 1         |
+-------------------------------------------------------------------------+
```

- **Verbatim Text Elements:**
  - Primary Header: `Semester Project` (20pt Bold, Times New Roman, Centered).
  - Project Title: `(Cricket Team & Player Registry System)` (18pt Bold, Times New Roman, Centered).
  - University Emblem: Cropped UET Lahore gold-and-navy gear crest (`report_output/uet_logo.png`), centered, width 2.5 inches.
  - Submitter Header: `Submitted by:` (14pt Bold, left margin 2.0 in).
  - Team Table (2 columns, borderless):
    - Row 1: `Saim Farooq` | `2025-CS-659`
    - Row 2: `Rehan Asif` | `2025-CS-658`
  - Supervisor Header: `Submitted to:` (14pt Bold).
  - Supervisor Name: `Mr. Zeeshan Ramzan` (13pt Regular).
  - Department Block:
    - `Department of Computer Science`
    - `University of Engineering and Technology`
    - `New Campus`
  - Date Stamp (referenced/stated): `October 2026`
  - Footer: `Page 1` right-aligned.

### 4.2 Front Matter Pages (Pages 2 to 4)
- **Pages 2 & 3: Content (Table of Contents):**
  - Heading: `Content` (20pt Bold, Centered).
  - Implementation: Real native Word TOC field code `{ TOC \o "1-3" \h \z \u }`. Word will populate the full heading hierarchy with dotted tab leaders and right-aligned page numbers.
- **Page 4: List of Tables & Figures:**
  - Heading: `List of figures and tables` (20pt Bold, Centered).
  - Subheading: `Tables` followed by native Word table of figures field `{ TOC \c "Table" }`.
  - Subheading: `Figures` followed by native Word table of figures field `{ TOC \c "Figure" }`.

---

## 5. Section-by-Section Prompts, Writing Hints & Spec Traceability

### 5.1 Main Report Body (Pages 5 to 10)

#### Page 5: 1. Abstract & 2. Introduction
- **Heading 1:** `Main Report Section`
- **Heading 2:** `1. Abstract`
  - *Placeholder:* `[STUDENT TO WRITE: Five-part structured academic abstract (exactly 250 words total). Follow the word budget below:]`
    - `[Part 1 - Background (35-45 words): Introduce international cricket administration, digital governance, and centralized sports registry ledgers.]`
    - `[Part 2 - Problem Statement (45-55 words): Describe operational vulnerabilities in amateur/franchise cricket: roster opacity, illegal squad submissions, manual spreadsheet chaos, and lack of cryptographically sealed rosters.]`
    - `[Part 3 - Available Solutions (40-50 words): Discuss limitations of generic platforms (ESPNcricinfo, commercial CMSs) which lack role-based squad lockdown, single-franchise manager tenancy, and lightweight embedded execution.]`
    - `[Part 4 - Our Solution (55-65 words): Present CricketStats Pro—a 3-tier Python/Flask + SQLite microservice featuring RBAC, single-use cryptographic invitation tokens, and immutable database trigger-enforced squad locks.]`
    - `[Part 5 - Advantages & Impact (35-45 words): Summarize verified results: 100% squad composition compliance, zero external database daemon requirement, sub-millisecond query responses, and rigorous audit trails.]`
  - *Writing hint:* `Writing hint: Word budget is strictly 250 words total. Do not cite external papers in the abstract. Reference system architecture: Flask, SQLite WAL, schema v14, 15 tables.`
- **Heading 2:** `2. Introduction`
  - *Placeholder:* `[STUDENT TO WRITE: Comprehensive introduction to the Cricket Team & Player Registry System. Detail the system designation ("CricketStats Pro"), administrative purpose, and core architectural components.]`
  - *Writing hint:* `Writing hint: Reference spec Part 1.1 and Part 2.1. Note the 3 user subsystems: Fan, Manager, Admin. State clearly that the application is zero-Jinja2 (vanilla JS client + REST API).`

#### Page 6: 3. Vision, 4. Problem Statement, 5. Objectives
- **Heading 2:** `3. Vision`
  - *Placeholder:* `[STUDENT TO WRITE: System vision statement outlining the long-term objective of establishing an authoritative, cryptographically accountable digital registry for international cricket federations.]`
  - *Writing hint:* `Writing hint: Use spec Part 1.2; emphasize digital modernization, data integrity, and tournament transparency.`
- **Heading 2:** `4. Problem Statement`
  - *Placeholder:* `[STUDENT TO WRITE: Technical problem statement detailing how traditional sports administration suffers from fragmented recordkeeping, lack of automated squad validation, unauthorized roster modifications, and opaque manager onboarding.]`
  - *Writing hint:* `Writing hint: Use spec Part 1.2; highlight lack of atomic submission locking and vulnerability to duplicate player entries.`
- **Heading 2:** `5. Objectives`
  - *Placeholder:* `[STUDENT TO WRITE: Document the 7 core technical objectives of the project using bold prefixes and precise verification criteria:]`
    - `1. Centralized Franchise & Player Ledger: ...`
    - `2. Role-Based Access Control (RBAC): ...`
    - `3. Cryptographic Manager Onboarding: ...`
    - `4. Real-Time Squad Validation Engine: ...`
    - `5. Immutable Submission Locking: ...`
    - `6. Comprehensive Audit Logging: ...`
    - `7. Lightweight Offline-First Portability: ...`
  - *Writing hint:* `Writing hint: Reference spec Part 1.4; ensure each objective corresponds to a measurable system capability.`

#### Page 7: 6. Scope
- **Heading 2:** `6. Scope`
  - *Placeholder:* `[STUDENT TO WRITE: Define the functional boundaries of the system. Detail all in-scope capabilities (franchise management, player profiles, manager invitations, squad drafting, tournament enrollment) and explicitly state all out-of-scope capabilities to prevent scope creep.]`
  - *Writing hint:* `Writing hint: Reference spec Part 1.5; OUT OF SCOPE: live ball-by-ball scoring, match simulation, fantasy betting, ticket booking, career statistics analytics, email SMTP delivery (tokens are shared out-of-band), password reset, and squad unlocking.]`

#### Page 8: 7. Tools and Technology & 8. System Design
- **Heading 2:** `7. Tools and Technology`
  - *Placeholder:* `[STUDENT TO WRITE: Detail the technology stack across all tiers, specifying exact runtime versions, architectural roles, and engineering rationale for each choice.]`
  - *Writing hint:* `Writing hint: Reference spec Part 2.4; Python 3.14.2, Flask 3.1.2, Werkzeug 3.1.4, SQLite 3.50.4 (WAL mode), Vanilla JS (ES6+), Pillow 13.0.0, Playwright, pytest 9.1.1. Zero Jinja2 templating.`
- **Heading 2:** `8. System Design`
  - *Placeholder:* `[STUDENT TO WRITE: System architecture description divided into two subsections: (I) Logical Request-Response Lifecycle & (II) Database Architecture detailing the 15 relational entities and foreign key cascade rules.]`
  - *Writing hint:* `Writing hint: Reference spec Part 2.1 and Part 9.1; list all 15 tables: Team, Players, Series, SeriesTeams, Squad, SquadSubmission, SeriesSquadPlayers, users, sessions, invitations, app_settings, audit_log, change_log, contact_messages, schema_version (v14).`

#### Page 9: 9. Related Work, 10. Team Members & Tasks, 11. Timeline
- **Heading 2:** `9. Related Work`
  - *Placeholder:* `[STUDENT TO WRITE: Comparative analysis of existing solutions (ESPNcricinfo, ICC Official Portal, Cricbuzz/CricHeroes), contrasting their analytical focus with CricketStats Pro's authoritative squad governance and lightweight embedded execution.]`
  - *Writing hint:* `Writing hint: Emphasize that commercial platforms focus on media consumption rather than cryptographically secured squad drafting and administrative franchise custody.`
- **Heading 2:** `10. Team Members & Individual Tasks`
  - *Placeholder:* `[STUDENT TO WRITE: Project task allocation matrix detailing the individual responsibilities of Saim Farooq (Backend architecture, SQLite triggers, API routes, security) and Rehan Asif (Frontend interfaces, vanilla JS, modal engines, testing). Include a structured table.]`
  - *Writing hint:* `Writing hint: Cite team members: Saim Farooq (2025-CS-659) and Rehan Asif (2025-CS-658).`
- **Heading 2:** `11. Timeline`
  - *Placeholder:* `[STUDENT TO WRITE: Phased 8-week developmental timeline covering: Week 1-2 (Reconnaissance & DDL schema), Week 3-4 (Backend API & RBAC), Week 5-6 (UI & Modal Engines), Week 7 (Audit triggers & verification), Week 8 (Testing & SRS documentation).]`
  - *Writing hint:* `Writing hint: Structure as an 8-week milestone table with deliverables and completion dates.`

#### Page 10: 12. Data Gathering Approach
- **Heading 2:** `12. Data Gathering Approach`
  - *Placeholder:* `[STUDENT TO WRITE: Explain the data collection and ingestion methodology. Describe how official ICC national team data and 250 international player profiles were gathered, sanitized, and ingested into SQLite via automated seed scripts.]`
  - *Writing hint:* `Writing hint: Reference spec Part 3.4 and Part 9.2; 10 national franchises, 25 players per team (250 total), realistic batting/bowling styles, and verified image assets.`

---

### 5.2 Requirements Chapter (Pages 11 to 16)

#### Pages 11 & 12: 1.1 Functional Requirements
- **Heading 1:** `Requirements`
- **Heading 2:** `1.1 Functional Requirements`
- **Table 1: Administrator Subsystem Functional Requirements (`FR-03-xx`)**
  - Pre-filled table containing columns: `Req ID`, `Requirement Description`, `Priority`, `Traceability / Implementation`.
  - Rows: `FR-03-01` (Franchise CRUD & FK locks), `FR-03-02` (Tournament Series Setup), `FR-03-03` (Manager Invitation Token Issuance), `FR-03-04` (Manager Revocation & Franchise Vacation), `FR-03-05` (Platform Branding & Customization), `FR-03-06` (Media & Branding Upload Sanitization). *(Note: Immutable Audit Logging operates autonomously at the system/middleware layer and is formally specified under NFR-03 Security & Auditability).*
- **Table 2: Team Manager Subsystem Functional Requirements (`FR-02-xx`)**
  - Columns: `Req ID`, `Requirement Description`, `Priority`, `Traceability / Implementation`.
  - Rows: `FR-02-01` (Cryptographic Onboarding via Invite), `FR-02-02` (Franchise-Scoped Player Management), `FR-02-03` (Draft Squad Curation & Privacy), `FR-02-04` (Squad Composition Validation - 11 to 25 & 1+ WK), `FR-02-05` (Permanent Squad Finalization & Lock).
- **Table 3: Fan Subsystem Functional Requirements (`FR-01-xx`)**
  - Columns: `Req ID`, `Requirement Description`, `Priority`, `Traceability / Implementation`.
  - Rows: `FR-01-01` (Fan Self-Service Registration), `FR-01-02` (Bearer Authentication & Session Management), `FR-01-03` (Player Search & Multi-Attribute Filtering), `FR-01-04` (Tournament Series Browsing), `FR-01-05` (Finalized Squad Inspection Modal), `FR-01-06` (Profile & Credential Customization).

#### Pages 12 & 13: 1.2 Non-Functional Requirements
- **Heading 2:** `1.2 Non-Functional Requirements`
- Subsections:
  - `1.2.1 Performance Requirements (NFR-01)`: 200ms API response at 95th percentile, sub-second initial page load, real-time client filtering (< 50ms).
  - `1.2.2 Reliability & Fault Tolerance (NFR-02)`: SQLite WAL journaling, zero data corruption on abnormal shutdown, 5000ms busy timeout.
  - `1.2.3 Security Requirements (NFR-03)`: PBKDF2 password hashing (1M iterations), SHA-256 session digests, strict RBAC, Pillow image sanitization, anti-enumeration tokens.
  - `1.2.4 Usability & Accessibility (NFR-04)`: Zero-scroll modal dialogs on 1366×768 laptops, WCAG AAA contrast theme (>13.5:1), distinctive role color badges.
  - `1.2.5 Maintainability & Modularity (NFR-05)`: Separation of concerns (`app.py`, `rbac.py`, `media.py`, `migrations.py`), automated schema migrations.
  - `1.2.6 Portability & Operating Environment (NFR-06)`: Cross-platform Python 3.10+ execution on Windows, Linux, macOS; zero external database server setup.
  - `1.2.7 Scalability & Capacity (NFR-07)`: Capacity for >= 1,000 players, 50 franchises, 100 series; compact SQLite database size (< 15MB).

#### Page 14: 1.3 Business Requirements
- **Heading 2:** `1.3 Business Requirements`
- Pre-filled structured bullet items:
  - `BR-01 (Centralized Governance):` The system must serve as the single authoritative source of truth for tournament rosters.
  - `BR-02 (Multi-Tenancy Isolation):` Team managers must operate strictly within their assigned franchise with zero cross-team data contamination.
  - `BR-03 (Public Transparency):` Official tournament lineups must be publicly accessible to fans once finalized.
  - `BR-04 (Accountability):` All franchise mutations and roster finalizations must be permanently recorded in an immutable audit ledger.
  - `BR-05 (Operational Independence):` The application must operate autonomously in local or hosted environments without ongoing cloud licensing costs.
  - `BR-06 (Integrity Assurance):` Incomplete or illegal squads must be prevented from entering competitive tournaments.

#### Page 15: 1.4 Business Rules & 1.5 User Requirements
- **Heading 2:** `1.4 Business Rules`
  - Pre-filled formal rules:
    - `RULE-001 (Squad Boundary Limit):` Finalized tournament squads must contain between 11 and 25 players inclusive.
    - `RULE-002 (Mandatory Wicket-Keeper):` Finalized tournament squads must include at least one designated Wicket-Keeper (`playerRole == 'WicketKeeper'`).
    - `RULE-003 (Immutable Terminal Lock):` Once a squad submission status is set to `'final'`, trigger `trg_squad_not_locked` aborts any subsequent insert, update, or delete.
    - `RULE-004 (Franchise Tenancy):` A Team Manager can only manage players belonging to their assigned `team_id`.
    - `RULE-005 (Manager Exclusivity):` A franchise may have at most one active manager and at most one pending invitation.
    - `RULE-006 (Invitation Expiration):` Invitation tokens expire after exactly 72 hours (3 days) and cannot be reused.
- **Heading 2:** `1.5 User Requirements`
  - Structured requirements by user class: Guest, Fan, Team Manager, Administrator.

#### Page 16: 1.6 External Interface, 1.7 Physical Requirements, 1.8 Development Constraints
- **Heading 2:** `1.6 External Interface Requirements`
  - `1.6.1 User Interface:` Responsive HTML5/CSS3 glassmorphic design, modal overlays, accessible contrast.
  - `1.6.2 Database Interface:` SQLite 3 connection via Python standard library `sqlite3`, WAL mode, foreign keys active.
  - `1.6.3 Network & API Interface:` RESTful JSON endpoints over HTTP/HTTPS, Bearer token authentication header.
- **Heading 2:** `1.7 Physical Requirements`
  - Hardware specs: Minimum dual-core CPU, 2 GB RAM, 500 MB storage. Modern Chromium/Firefox browser.
- **Heading 2:** `1.8 Development Constraints`
  - Single-node embedded architecture, synchronous SQLite write lock, zero paid third-party dependencies, token stored in `localStorage`.

---

### 5.3 Design Specifications Chapter (Pages 17 to 40)

#### Pages 17 to 29: 2.1 Wireframes (14 Wireframes & Element Tables)
- **Heading 1:** `Design Specifications`
- **Heading 2:** `2.1 Wireframes`
- Under each wireframe:
  1. Screenshot frame: `[INSERT SCREENSHOT: Figure X - <Screen Name, Role, State>]`
  2. Caption: `Figure X : <Wireframe Name> Wireframe` (using Word SEQ field)
  3. Element Table: Columns `Sr NO.`, `Element Name`, `UI Component / Behavior`, `Interaction (Guest / Fan / Manager / Admin)`

**Wireframe Mapping:**
- **Page 17:** Figure 1: `WIRE-001` Landing Portal (`landing.html`) + Table 4: Landing Page Elements (9 verified elements: `T1` Header & Logo, `T2` Hero Eyebrow & Title, `T3` Hero Action CTAs, `T4` Hero Silhouette Visual Showcase, `T5` About Platform Section, `T6` What's Inside Feature Grid, `T7` How It Works 3-Step Flow, `T8` CTA Conversion Banner, `T9` Footer & Contact Modal).
- **Page 18:** Figure 2: `WIRE-002` User Login (`login.html`) + Table 5: Login Page Elements.
- **Page 19:** Figure 3: `WIRE-003` Fan Registration (`signup.html`) + Table 6: Fan Registration Elements.
- **Page 20:** Figure 4: `WIRE-004` Manager Registration (`register-manager.html`) + Table 7: Manager Registration Elements.
- **Page 21:** Figure 5: `WIRE-005` Fan Dashboard (`index.html`) + Table 8: Fan Dashboard Elements.
- **Page 22:** Figure 6: `WIRE-006` National Franchises Directory (`teams.html`) + Table 9: Teams Directory Elements.
- **Page 23:** Figure 7: `WIRE-007` Team Roster Explorer (`roster.html`) + Table 10: Team Roster Elements.
- **Page 24:** Figure 8: `WIRE-008` Global Player Registry (`players.html`) + Table 11: Players Registry Elements.
- **Page 25:** Figure 9: `WIRE-009` Tournament Series Management (`series.html`) + Table 12: Series Elements.
- **Page 26:** Figure 10: `WIRE-010` Squad Selection Engine Modal (`#squadSelectModal`) + Table 13: Squad Selector Elements.
- **Page 27:** Figure 11: `WIRE-011` Public Squad Inspection Modal (`#squadViewModal`) + Table 14: Squad View Elements.
- **Page 28:** Figure 12: `WIRE-012` Admin Control Center (`admin.html`) + Table 15: Admin Console Elements.
- **Page 29:** Figure 13: `WIRE-013` User Profile (`profile.html`) + Table 16: Profile Settings Elements.
             Figure 14: `WIRE-014` Mobile Navigation Drawer (`navbar.js`) + Table 17: Mobile Drawer Elements.

#### Pages 30 to 37: 2.2 Formal Use Cases (9 Two-Column Use Case Tables)
- **Heading 2:** `2.2 Use cases`
- Every use case formatted in the exact reference table schema:
  - Header: `Table X : <Use Case Name> use case`
  - Field: `Name`
  - Field: `Participating Actor`
  - Field: `Goals`
  - Field: `Triggers`
  - Field: `Pre-conditions`
  - Field: `Post-conditions`
  - Field: `Basic Flow` -> Sub-table with 2 columns: `Actor` | `System` (numbered sequential actions)
  - Field: `Alternative Flow`
  - Field: `Exceptions`
  - Field: `Qualities` (Bulleted: Fast, Secure, Responsive, Atomic, Audit-compliant)

**Use Case Mapping:**
- **Page 30:** Table 18: `UC-01` Fan User Registration & Authentication (Actor: Guest -> Fan; Basic Flow: 1-7; Exceptions: duplicate email, weak password).
- **Page 31:** Table 19: `UC-02` Public Player Registry Exploration (Actor: Fan/Guest; Basic Flow: 1-6; Real-time search & role filter).
- **Page 32:** Table 20: `UC-03` Team Manager Cryptographic Invitation & Onboarding (Actors: Admin, Manager Candidate; Token issuance, verification, single-use acceptance).
- **Page 33:** Table 21: `UC-04` Tournament Squad Drafting (Save as Draft) (Actor: Team Manager; 0-25 player selection, private draft persistence).
- **Page 34:** Table 22: `UC-05` Tournament Squad Finalization & Permanent Locking (Actor: Team Manager; 11-25 validation, WK check, trigger locking).
- **Page 35:** Table 23: `UC-06` National Franchise Lifecycle Management (Actor: Admin; Franchise creation, edit, cascade protection check).
- **Page 36:** Table 24: `UC-07` Player Profile Registration & Portrait Upload (Actors: Manager, Admin; Form entry, Pillow sanitization, WebP conversion).
- **Page 37:** Table 25: `UC-08` Tournament Series Setup & Enrollment (Actor: Admin; Tournament name, host nation, multi-team enrollment).
             Table 26: `UC-09` Manager Revocation & Franchise Vacation (Actor: Admin; Revoking invite or removing manager, vacating franchise).

#### Page 38: 2.3 User Stories & Acceptance Criteria
- **Heading 2:** `2.3 User Stories`
- 20 complete user stories (`US-01` to `US-20`) in standard Agile format: `"As a [Role], I want [Feature] so that [Benefit]"` accompanied by bulleted acceptance criteria:
  - Fan Stories: `US-01` (Registration), `US-02` (Login), `US-03` (Player Search), `US-04` (Role Filtering), `US-05` (Tournament Browsing), `US-06` (Squad Inspection), `US-07` (Profile Editing), `US-08` (Avatar Upload), `US-09` (Password Change).
  - Manager Stories: `US-10` (Manager Onboarding), `US-11` (Player Addition), `US-12` (Player Editing), `US-13` (Squad Drafting), `US-14` (Live Mix Feedback), `US-15` (Squad Finalization).
  - Admin Stories: `US-16` (Franchise Creation), `US-17` (Deletion Protection), `US-18` (Invitation Issuance), `US-19` (Tournament Setup), `US-20` (Platform Branding & Customization).
  - *Architectural Note on Audit Logging:* Audit logging is an autonomous system capability (`NFR-03`), where the backend middleware silently records security events into `audit_log` without user intervention; it is not an end-user Admin UI story. Admin interactive capabilities are properly represented by `US-20` (Branding Customization) and `US-18` (Manager Governance).

#### Pages 39 & 40: 2.4 Storyboards
- **Heading 2:** `2.4 Storyboards`
- **Page 39:**
  - Figure 15: `SB-01: Fan Discovery & Squad Inspection Storyboard` (Bordered frame + Flowchart diagram + Caption).
  - Figure 16: `SB-02: Manager Team Onboarding & Squad Finalization Storyboard` (Bordered frame + Flowchart diagram + Caption).
- **Page 40:**
  - Figure 17: `SB-03: Administrator League Setup & Governance Storyboard` (Bordered frame + Flowchart diagram + Caption).

---

### 5.4 References & Verification Chapter (Page 41)

#### Page 41: References & Quality Assurance Summary
- **Heading 1:** `References`
- **Formal Academic & Standards Citations:**
  1. IEEE Std 830-1998: *IEEE Recommended Practice for Software Requirements Specifications.*
  2. ISO/IEC/IEEE 29148:2018: *Systems and Software Engineering — Life Cycle Processes — Requirements Engineering.*
  3. NIST Special Publication 800-63B: *Digital Identity Guidelines: Authentication and Lifecycle Management.*
  4. OWASP Foundation: *OWASP Top 10: 2021 — The Ten Most Critical Web Application Security Risks.*
  5. Pallets Projects: *Flask Framework Documentation (Version 3.1.2).*
  6. SQLite Consortium: *SQLite Architectural Specifications & Write-Ahead Logging (WAL) Mode.*
  7. Marylebone Cricket Club (MCC): *The Laws of Cricket (2017 Code 3rd Edition - 2022).* Law 27: The Wicket-Keeper.
- **Verification & Automated Test Suite Results (17 Pytest Cases):**
  - Summary table detailing test suite execution: **16 Passed, 1 Skipped, 0 Failed**.
  - Highlights: Schema migration tests, RBAC authorization boundaries, squad trigger locking tests, Pillow image sanitization, invitation token expiry.
- **Discrepancy & Defect Register (`GAP-001` to `GAP-008`):**
  - Summary of verified codebase nuances (e.g., `GAP-001` password placeholder discrepancy: UI shows 6 chars, backend strictly enforces 8 chars; `GAP-002` wicket-keeper check in JS vs DB trigger lock).

---

## 6. Screenshot Checklist & Verification Matrix

Below is the complete checklist for all 14 wireframe screenshot slots. Each entry specifies the exact figure number, UI page, user role to authenticate as, and the specific screen state or modal to capture:

| Fig # | Wireframe ID | UI Page / File | User Role | Required State & Data to Capture |
|---|---|---|---|---|
| **Fig 1** | `WIRE-001` | `landing.html` | Guest / Authenticated Fan | Complete landing portal: Navigation header with dynamic auth buttons, hero section with "CRICKET REGISTRY" eyebrow, headline, CTAs ("Register Now"/"Open Dashboard", "Login"/"Browse Players"), illuminated silhouette showcase (Neon Cricket Heroes Poster: Batsman, Bowler, Wicketkeeper), "About the Platform", "What's Inside" 3 feature cards, "Three Simple Steps" workflow cards, neon lime CTA banner ("Create Your Free Account"), and footer with contact modal trigger. |
| **Fig 2** | `WIRE-002` | `login.html` | Unauthenticated Guest | Centered dark sign-in card with email and password inputs, role-dispatch notice, and sign-up link. |
| **Fig 3** | `WIRE-003` | `signup.html` | Unauthenticated Guest | Centered fan registration card showing Full Name, Email, Password, and Confirm Password fields. |
| **Fig 4** | `WIRE-004` | `register-manager.html` | Candidate (Valid Token) | Onboarding card displaying validated token banner ("Assigned Team: Pakistan"), email, and password set fields. |
| **Fig 5** | `WIRE-005` | `index.html` | Authenticated Fan | Personalized dashboard displaying "Welcome back, [Fan Name]!", active tournament teaser cards, and quick links. |
| **Fig 6** | `WIRE-006` | `teams.html` | Authenticated Fan / Manager | Responsive grid of national franchises showing national flags, 3-letter codes ("PAK", "IND"), and player counts. |
| **Fig 7** | `WIRE-007` | `roster.html` | Authenticated User | Pakistan team roster view showing team flag header, manager name, role filter pills, and 4-column player card grid. |
| **Fig 8** | `WIRE-008` | `players.html` | Authenticated Fan / Manager | Global player registry with active search bar, team/role dropdowns, and player cards with role-colored badges. |
| **Fig 9** | `WIRE-009` | `series.html` | Authenticated Manager | Tournament series hub displaying series cards ("Asia Cup 2026"), enrolled teams, and "Pick Squad" action buttons. |
| **Fig 10** | `WIRE-010` | `series.html` (`#squadSelectModal`) | Team Manager (`PAK`) | Split-screen squad selector: Left panel with 25 selectable player cards; Right panel showing live progress (e.g., "15 / 25 Selected"), role mix capsules, and green Finalize button. |
| **Fig 11** | `WIRE-011` | `series.html` (`#squadViewModal`) | Authenticated Fan | Read-only squad inspection modal showing "Final Squad Locked" green pill badge, role breakdown bar, and 15 player portrait cards. |
| **Fig 12** | `WIRE-012` | `admin.html` | System Administrator (`admin`) | Multi-tab admin console with "Managers & Invitations" tab active, showing active managers table, pending invitations table, and "+ Invite Manager" button. |
| **Fig 13** | `WIRE-013` | `profile.html` | Authenticated User | User profile view showing current avatar, upload/remove photo buttons, name update form, and password change card. |
| **Fig 14** | `WIRE-014` | Viewport <= 768px | Any Authenticated User | Mobile drawer slide-in navigation view showing drawer header, user role pill, navigation links, and sign-out button. |

---

## 7. Fixed IDs & Data Tables Pre-Fill Reference

### 7.1 Verified Entity Tables (15 Tables)
- `Team` (PascalCase singular: `id`, `name`, `code`, `logo_url`, `created_at`)
- `Players` (PascalCase plural: `id`, `team_id`, `name`, `role`, `batting_style`, `bowling_style`, `image_url`)
- `Series` (PascalCase: `id`, `name`, `host_country`, `created_at`)
- `SeriesTeams` (PascalCase: `series_id`, `team_id`)
- `Squad` (PascalCase: `id`, `team_id`, `name`)
- `SquadSubmission` (PascalCase: `id`, `series_id`, `team_id`, `status` ['draft','final'], `submitted_at`)
- `SeriesSquadPlayers` (PascalCase: `series_id`, `team_id`, `player_id`)
- `users` (lowercase: `id`, `email`, `password`, `fullname`, `role` ['guest','fan','manager','admin'], `team_id`, `avatar_url`, `created_at`)
- `sessions` (lowercase: `id`, `user_id`, `token_hash`, `expires_at`, `created_at`)
- `invitations` (lowercase: `id`, `team_id`, `email`, `token_hash`, `status` ['pending','accepted','revoked'], `expires_at`, `created_at`)
- `app_settings` (lowercase: `key`, `value`)
- `audit_log` (lowercase: `id`, `user_id`, `action`, `details`, `ip_address`, `created_at`)
- `change_log` (lowercase: `id`, `entity_type`, `entity_id`, `change_type`, `old_value`, `new_value`, `created_at`)
- `contact_messages` (lowercase: `id`, `name`, `email`, `message`, `created_at`)
- `schema_version` (lowercase: `version` = 14)

### 7.2 Requirements & Rules Register
- **Functional Requirements:**
  - Fan Subsystem: `FR-01-01` to `FR-01-06`
  - Manager Subsystem: `FR-02-01` to `FR-02-05`
  - Administrator Subsystem: `FR-03-01` to `FR-03-06`
- **Non-Functional Requirements:** `NFR-01` to `NFR-07`
- **Business Requirements:** `BR-01` to `BR-06`
- **Business Rules:** `RULE-001` to `RULE-013`
- **Use Cases:** `UC-01` to `UC-09`
- **User Stories:** `US-01` to `US-20`
- **Wireframes:** `WIRE-001` to `WIRE-014`
- **Storyboards:** `SB-01` to `SB-03`
- **Automated Tests:** 17 Pytest test cases (`test_migrations.py`, `test_rbac.py`, `test_squad_validation.py`)

---

## 8. Known Spec Conflicts & Authoritative Verdicts

The Master Specification contains certain conflicting claims between the verified evidence core (Parts 0–12) and earlier working notes or draft appendices (Parts 13–24). The following table documents these discrepancies and the authoritative verdict applied in this template:

| Conflict Issue | Stale / Conflicting Claim (Parts 13-24) | Verified Ground Truth (Parts 0-12 Core) | Template Implementation Decision |
|---|---|---|---|
| **Database Table Names** | Lowercase plural: `teams`, `players`, `series_teams`, 12 or 16 tables. | Exactly 15 tables in `sqlite_master`. `Team` is singular PascalCase; `Players`, `Series`, `Squad`, `SquadSubmission`, `SeriesSquadPlayers` are PascalCase. User tables (`users`, `sessions`, `invitations`, `audit_log`, etc.) are lowercase. | Used Parts 0-12 exact table names and schema version 14. |
| **Password Column Name** | `users.password_hash` | `users.password` (stored as PBKDF2-HMAC-SHA256 string with 1,000,000 iterations). | Used `users.password`. |
| **Session Token Format & Hash** | 64-character hexadecimal session token. | 32-byte URL-safe base64 token (`token_urlsafe(32)`, 43 characters string), hashed in `sessions.token_hash` via SHA-256 digest. Expiry: 7 days. | Used 32-byte URL-safe base64 with SHA-256 digest. |
| **Invitation Expiration Window** | Invitations expire in 7 days (168 hours). | Invitations expire in exactly **3 days / 72 hours** (`datetime('now', '+3 days')`). Stored as SHA-256 hash. | Used 3 days (72 hours). |
| **Manager Registration Route** | `/api/auth/register-manager` or `/api/managers/register`. | `GET /api/invitations/verify?token=...` for token check; `POST /api/invitations/accept` for account creation. | Used `/api/invitations/verify` and `/api/invitations/accept`. |
| **Register HTTP Status Code** | Returns HTTP 200 OK on user registration. | Returns HTTP 201 Created with session token and user profile object. | Used HTTP 201 Created. |
| **Login Role Redirections** | Managers redirect to `index.html` or `roster.html`. | `admin` redirects to `admin.html`, `manager` redirects to `series.html`, `fan` redirects to `index.html`. | Used `series.html` for managers, `admin.html` for admin, `index.html` for fans. |
| **Team Deletion Behavior** | Cascading delete automatically removes players and series links. | Four strict **409 Conflict pre-flight blockers**: deletion is blocked if team has players, series participation, an active manager, or pending invitations. | Used 4 pre-flight blockers with HTTP 409 Conflict. |
| **Media Upload Endpoint & Limits** | 5 MB upload limit, `/api/uploads/*`. | Max 2 MB, dedicated endpoints: `POST /api/uploads/avatar`, `POST /api/uploads/flag`, `POST /api/uploads/player`. Pillow validates format, strips EXIF, converts to `.webp`. | Used 2 MB limit, Pillow sanitization, exact directories. |
| **Squad Composition Rules** | Backend SQL triggers check wicket-keeper and 11-25 limits. | Frontend (`series.js`) enforces 11-25 players and 1+ Wicket-Keeper. Backend (`app.py`) checks >= 11 players. Database trigger `trg_squad_not_locked` strictly enforces permanent locking once status is `'final'`. | Documented frontend validation vs database trigger lock accurately. |
| **Verified Data Counts** | 121 or 125 series, 10 teams only. | Exactly 125 users, 129 series, 250 players (25 per team across 10 teams), 10 rows in `Squad`, 11 rows in `Team` (10 real + 1 test artifact). | Used verified database counts. |
| **Out-of-Scope Capabilities** | Speculated live scoring engine, rankings, and ticketing. | Strictly OUT OF SCOPE: live scoring, career stats, rankings, ticketing, email delivery (links copied out-of-band), password reset, squad unlocking. | Explicitly marked out of scope in all sections. |
| **Admin Audit Log Tab vs Autonomous Logging** | Admin console contains a third "Audit Log" tab to view real-time authentication and security logs (stale Part 17 / US-20). | No audit log viewer UI or GET endpoint exists in `admin.html`. `audit_log` table exists and is populated autonomously by backend middleware (`rbac.py:record_audit`) across 20+ mutation endpoints. | Replaced `US-20` with Platform Branding & Customization (matching `admin.html:tab-branding`). Documented Audit Logging under `NFR-03` (Security & Auditability) as an autonomous system-level capability. |

---

## 9. Automated Rebuild Instructions for AI Systems

To programmatically recreate `Cricket_Registry_SRS_Template.docx` and its verified PDF export from this blueprint alone, follow these instructions:

### 9.1 Environment & Tooling
- **Language & Runtime:** Python 3.10+ on Windows / Linux / macOS.
- **Required Library:** `python-docx` (>= 1.1.0) and `Pillow` (>= 10.0.0).
- **Word COM Automation:** On Windows, utilize PowerShell or `win32com.client` to interface with Microsoft Word (`WINWORD.EXE`) to refresh dynamic fields and render the PDF.

### 9.2 Generating the Document (`generate_docx.py`)
1. **Initialize Document:**
   ```python
   from docx import Document
   from docx.shared import Inches, Pt, RGBColor
   from docx.enum.text import WD_ALIGN_PARAGRAPH
   from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
   from docx.oxml import OxmlElement
   from docx.oxml.ns import qn, nsdecls
   from docx.oxml import parse_xml

   doc = Document()
   ```
2. **Configure Page Geometry & Double Border:**
   Set section dimensions to A4 (8.27 in × 11.69 in) with 1.0-inch margins. Inject `<w:pgBorders w:offsetFrom="page">` with `<w:top w:val="double" w:sz="12" ... />` on all four boundaries.
3. **Configure Right-Aligned Footer with Page Field:**
   ```python
   def setup_footer(section):
       footer = section.footer
       p = footer.paragraphs[0]
       p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
       p.text = "Page "
       run = p.add_run()
       fldSimple = parse_xml(r'<w:fldSimple %s w:instr="PAGE"/>' % nsdecls('w'))
       run._r.append(fldSimple)
   ```
4. **Configure Real Table of Contents & List of Figures Fields:**
   ```python
   def add_toc_field(p):
       run = p.add_run()
       fldSimple = parse_xml(r'<w:fldSimple %s w:instr="TOC \o &quot;1-3&quot; \h \z \u"/>' % nsdecls('w'))
       run._r.append(fldSimple)

   def add_list_of_tables(p):
       run = p.add_run()
       fldSimple = parse_xml(r'<w:fldSimple %s w:instr="TOC \c &quot;Table&quot;"/>' % nsdecls('w'))
       run._r.append(fldSimple)

   def add_list_of_figures(p):
       run = p.add_run()
       fldSimple = parse_xml(r'<w:fldSimple %s w:instr="TOC \c &quot;Figure&quot;"/>' % nsdecls('w'))
       run._r.append(fldSimple)
   ```
5. **Create SEQ Caption Fields:**
   For captions, construct Word `w:fldSimple` with `w:instr="SEQ Figure \* ARABIC"` or `w:instr="SEQ Table \* ARABIC"`.
6. **Apply Shaded Placeholders & Writing Hints:**
   Add styled paragraphs using light grey shading (`#F3F4F6`), dark grey text (`#374151`), and italic font formatting.
7. **Build Wireframe Screenshot Frames:**
   Construct a single-cell table with border `#9CA3AF`, height 3.0 inches, width 6.2 inches, shaded `#F9FAFB`, containing centered italic text: `[INSERT SCREENSHOT: Figure X - <Screen, Role, State>]`.
8. **Build Two-Column Use Case Tables:**
   Construct tables using the exact 10-row reference schema: Name, Participating Actor, Goals, Triggers, Pre-conditions, Post-conditions, Basic Flow (sub-table or 2 columns: Actor / System), Alternative Flow, Exceptions, Qualities.

### 9.3 Verification & PDF Export via Word COM
Execute the following PowerShell command to launch Microsoft Word in headless mode, refresh the Table of Contents, update all SEQ caption and page fields, and export the document to PDF:

```powershell
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$docPath = (Resolve-Path "report_output\Cricket_Registry_SRS_Template.docx").Path
$pdfPath = (Join-Path (Resolve-Path "report_output").Path "Cricket_Registry_SRS_Template_preview.pdf")
$doc = $word.Documents.Open($docPath)
$doc.Fields.Update()
foreach ($toc in $doc.TablesOfContents) { $toc.Update() }
foreach ($tof in $doc.TablesOfFigures) { $tof.Update() }
$doc.ExportAsFixedFormat($pdfPath, 17) # 17 = wdExportFormatPDF
$doc.Close([ref]$false)
$word.Quit()
```

---
*End of Blueprint — reportDesign.md*
