# CIT Research Matrix

An interactive, static website for exploring the research landscape of the **TUM School of Computation, Information and Technology (CIT)**. It covers professors from the four CIT departments: Computer Science (**CS**), Computer Engineering (**CE**), Electrical Engineering (**EE**) and Mathematics (**MATH**).

The site has two pages:

| Page | File | What it answers |
| --- | --- | --- |
| **Network Map** | `index.html` | *Who is connected to which institute, research group, focus area, funding topic or partner university?* |
| **Research Explorer** | `research-explorer.html` | *Which research themes exist across CIT, and who works on them?* |

All data comes from an internal research questionnaire answered by CIT professors (111 professors at the time of writing).

---

## Table of contents

1. [Features](#1-features)
   - [Network Map](#11-network-map-indexhtml)
   - [Research Explorer](#12-research-explorer-research-explorerhtml)
   - [Shared professor profile](#13-shared-professor-profile)
2. [Developer notes (for successors)](#2-developer-notes-for-successors)
   - [Tech stack and architecture](#21-tech-stack-and-architecture)
   - [Repository layout](#22-repository-layout)
   - [Running locally](#23-running-locally)
   - [Deployment](#24-deployment)
   - [Data model: data.json](#25-data-model-datajson)
   - [Data pipeline](#26-data-pipeline)
   - [Common maintenance tasks](#27-common-maintenance-tasks)

---

## 1. Features

### 1.1 Network Map (`index.html`)

A force-directed network graph (built with Apache ECharts) that links professors to their departments and affiliations.

**Graph structure**

- **Department nodes** (large circles, CS / CE / EE / MATH) form the centre of the graph.
- **Professor nodes** (small circles, colour of their department) are attached to their department and labelled with their surname.
- **Affiliation nodes** appear on the outer ring **only when you select them** in a filter menu. Edges are drawn from each professor to each selected affiliation they have.
- The graph can be zoomed (scroll), panned (drag the background), and nodes can be dragged.

**Top filter bar**

| Control | Behaviour |
| --- | --- |
| **Department toggles** (CS, CE, EE, MATH) | Show or hide all professors of a department. All are on by default. |
| **Institutes** | Multi-select dropdown, grouped into **TUM IRI** (yellow: MDI, MDSI, MEP, MIBE, MIRMI), **Verbundprojekte** (orange: 6G Life, MCQST), **Cooperations** (brick red: MCML, MQV, MUDS, One Munich) and **Other** (grey: anything not listed in the groups). |
| **CIT Research Groups** | Multi-select dropdown, grouped under department headings. Each group node gets the border colour of its owning department. |
| **TUM Focus Area** | Multi-select dropdown. *TUM Security and Defence Alliance* is pinned to the top in a lighter blue. |
| **EU Research Topics** | Multi-select dropdown in a fixed order (European Innovation Council and European Defence Fund are shown in light green, the others in dark green). |
| **BMFTR Emerging** | Multi-select dropdown of German federal ministry (BMFTR) emerging-technology topics, in a fixed order. |
| **TUM Global Partners** | Multi-select dropdown of TUM's strategic partner universities (scrollable). |

Every dropdown has **Select All / Deselect All** shortcuts. Opening one dropdown closes the others, and clicking outside closes them all. Nothing is selected by default, so the first view shows only departments and professors.

**AND / OR logic toggle (bottom-right, eye icon)**

Controls how selections in **different** filter categories combine:

- **AND** (default): a professor is shown only if they match **every** category that has at least one selection (for example, "in MCML **and** in the Quantum Technology BMFTR topic").
- **OR**: a professor is shown if they match **any** category that has a selection.

Within a single category, selections are always combined with OR (a professor needs to match at least one of the selected items). Department toggles are always applied first.

**Click interactions (right-hand drawer)**

- **Click a department, institute, group, focus area, EU topic, BMFTR topic or partner node** to open a drawer listing all its members, sorted by department (CS, CE, EE, MATH) and then by name. Departments and known institutes have a title link to their official website (see `orgUrls` in `index.html`).
- **Click a professor node** to open their full profile (see [1.3](#13-shared-professor-profile)).

### 1.2 Research Explorer (`research-explorer.html`)

A zoomable **bubble map** (built with D3.js) of automatically generated **semantic research clusters**. Each bubble is one cluster of related, self-reported research keywords. The clusters come from the offline Python pipeline (see [2.6](#26-data-pipeline)); the page currently uses the `0.675` distance-threshold run (85 clusters).

> The page shows a disclaimer: clusters are **generated themes, not official CIT Research Groups**. Bubble position carries no meaning, and shared cluster membership is not evidence of actual collaboration.

**Header statistics**

Live counters for *Clusters*, *Unique keywords* and *Represented professors*. When filters are active they show `visible / total`.

**Controls**

| Control | Behaviour |
| --- | --- |
| **Search** | Case- and accent-insensitive search across cluster names, keywords and professor names (debounced). |
| **Department toggles** | Only professors from the selected departments count towards a cluster, and only keywords reported by those professors are kept. Clusters with no remaining professors disappear. |
| **Min. professors** slider | Hide clusters with fewer than *N* professors. The maximum is set automatically from the data. |
| **Size by** | Bubble area is proportional to the number of **Professors** (default) or **Keywords**. |
| **Reset filters** | Restores all defaults. |

**Bubble map**

- **Colour** = dominant department (the department with more than 50% of the cluster's professors). Clusters without a majority are white with a **dashed border** ("Mixed"). A legend sits at the bottom-left.
- **Labels** show the cluster name plus the professor or keyword count. They hide automatically when too small to read and reappear as you zoom in.
- **Zoom and pan** with the scroll wheel and drag, or with the **+ / − / 1:1** buttons (top-right).
- **Hover** (or keyboard focus) shows a tooltip with counts and a department distribution bar.
- **Click** (or Enter / Space) selects a cluster and fades the others. Click it again, click the background, or press **Esc** to clear.
- Bubbles animate smoothly whenever filters change and re-layout on window resize.

**Cluster detail panel (right)**

When a cluster is selected the panel shows:

- Cluster ID, name, and counts (professors, keywords, research groups, dominant department).
- **Department distribution** bar.
- **Research keywords** as chips. Clicking a chip **highlights the professors who reported that keyword** and dims the others.
- **Associated professors**. Clicking one opens their profile drawer, including their research keywords and proposed research areas.
- **CIT Research Groups represented**, with professor counts.
- **Proposed potential research areas** from these professors, with who proposed them.

**Accessibility and responsiveness**

Bubbles, chips and buttons are keyboard-accessible with visible focus rings and ARIA labels. The layout stacks vertically below 960px, and animations are reduced when the user prefers reduced motion. **Esc** closes the profile drawer first, then the cluster selection.

### 1.3 Shared professor profile

Both pages use the same profile drawer (`assets/professor-profile.js`), which shows:

- Name (linked to the professor's website when one is set)
- Department badge
- Institutes
- CIT Research Groups (with department badges)
- TUM Focus Area, EU Research Topics, BMFTR Emerging, TUM Global Partners
- *(Research Explorer only)* Research keywords and potential research areas

### 1.4 Navigation

A shared top navigation (styled by `assets/shared.css`) switches between **Network Map** and **Research Explorer**. The browser tab shows the TUM logo (`favicon.svg`).

---

## 2. Developer notes (for successors)

### 2.1 Tech stack and architecture

- **Plain static site.** There is no framework, no bundler, no `package.json` and no build step for the website itself. Each page is a single self-contained HTML file with inline `<style>` and `<script>`.
- **Libraries are loaded from CDNs** (no local copies):
  - `index.html`: [Apache ECharts 5.4.3](https://echarts.apache.org/) (graph) and jQuery 3.6.0 (DOM and events).
  - `research-explorer.html`: [D3.js 7.9.0](https://d3js.org/) (bubble packing, zoom, transitions). Vanilla JS, no jQuery.
- **Shared code** lives in `assets/`:
  - `assets/shared.css`: navigation and drawer styles.
  - `assets/professor-profile.js`: exposes a global `window.CITProfile` with `DEPT_STYLE`, `escapeHtml`, `visibleGroups`, `buildProfessorProfileHtml`, `openProfessorProfile` and `closeProfessorProfile`.
- **Data is fetched at runtime** with `fetch` / `$.getJSON` from JSON files in the repository. Because of this, the pages **must be served over HTTP**; opening them via `file://` will fail with a "could not load data" message.
- **Database: Google Sheets.** The source of truth is the [CIT Research Matrix Google Sheet](https://docs.google.com/spreadsheets/d/1AdJkN4nyu5pZikwPwm1-mwDRmT76-woAZ_hqxoxe_ZA/edit?usp=sharing). Its Apps Script automatically generates `data.json` from the sheet (see [Data pipeline](#26-data-pipeline)).
- **Offline tooling** (not needed to run the site):
  - `scripts/build-data.mjs` (Node.js) is a legacy converter from the questionnaire Excel export to `data.json`, superseded by the Apps Script.
  - `semantic_clustering.py` (Python) produces the semantic clusters used by the Research Explorer.
  - `compare_clusters.py` (Python) prints a table comparing clustering runs.

### 2.2 Repository layout

```
.
├── index.html                  # Network Map page (ECharts + jQuery)
├── research-explorer.html      # Research Explorer page (D3)
├── favicon.svg                 # TUM logo used as the tab icon
├── data.json                   # Main dataset: one record per professor
├── assets/
│   ├── shared.css              # Shared nav + drawer styles
│   └── professor-profile.js    # Shared profile drawer (window.CITProfile)
├── data/
│   └── Research_Questionnaire_Overview_updated-*.xlsx   # Raw questionnaire export
├── scripts/
│   └── build-data.mjs          # Legacy Excel -> data.json converter (replaced by Apps Script)
├── semantic_clustering.py      # Keyword embedding + clustering pipeline
├── compare_clusters.py         # Compare cluster counts across thresholds
└── semantic_output/            # Pipeline outputs
    ├── *.json / *.csv          # Default run (distance threshold 0.35)
    └── threshold_<x>/          # Runs at 0.45, 0.55, 0.65, 0.675, 0.70, 0.725, 0.75
        ├── analysis_metadata.json
        ├── research_clusters.json   # <- threshold_0.675 is used by the Research Explorer
        ├── research_topics.json
        ├── cluster_review.csv
        └── topic_match_review.csv
```

### 2.3 Running locally

Any static file server works. From the repository root:

```bash
# Python 3
python3 -m http.server 8000

# or Node.js
npx serve .
```

Then open <http://localhost:8000/> (Network Map) or <http://localhost:8000/research-explorer.html>.

There is nothing to install for the website itself. Edit the HTML/JS/CSS and refresh the browser.

### 2.4 Deployment

Because the site is purely static, it can be hosted anywhere that serves files: GitHub Pages, Vercel (static, no build command, output directory = repository root), or a TUM web server. This repository is connected to a Vercel project, and the Research Explorer's error message references GitHub Pages, so both have been used.

- Work on a feature branch and open a pull request into `main`. Merging to `main` publishes the site if automatic deployments are enabled.
- Do not add a build step unless you also update the hosting configuration.

### 2.5 Data model: `data.json`

`data.json` is a JSON **array**, one object per professor:

```jsonc
{
  "name": "Prof. Dr. ... Holger Boche",            // Full titled name; must be unique (used as an ID)
  "dept": "CE",                                     // One of: CS, CE, EE, MATH
  "inst": ["6G Life", "MCQST", "MQV"],              // Institutes / research units (short names)
  "research_group": [                               // CIT Research Groups
    { "group_name": "Communications", "group_dept": "CE" }
  ],
  "TUM Focus Area": ["TUM Security and Defence Alliance"],
  "EU Research Topics": ["Digital, Industry and Space"],
  "BMFTR Emerging": ["Quantum Technology"],
  "TUM Global Partners": ["Imperial College London, UK"],
  "research_keywords": ["Information Theory"],      // Free-text keywords (input to clustering)
  "potential_research_areas": [],                   // Proposed future research areas (free text)
  "website": ""                                     // Optional personal page URL
}
```

Important conventions:

- **Key names containing spaces** (`"TUM Focus Area"` etc.) are used verbatim by the code (`FOCUS_AREA_KEY`, `EU_TOPIC_KEY`, `BMFTR_KEY`, `PARTNER_KEY` in `index.html`). Renaming a key means updating the code too.
- **Strings must match exactly** across professors for them to share a node (for example, `"MCML"` and `"MCML "` would be two different institutes).
- **Professor names** are the join key between `data.json` and `semantic_output/*/research_clusters.json`. The Research Explorer matches them after Unicode normalisation and whitespace collapsing. Unmatched names are logged in the browser console as `Professors not found in data.json`.
- Missing list fields are tolerated by the front end (treated as empty), but keep them present as `[]` for consistency. The clustering script **requires** `research_keywords` and `potential_research_areas` to be arrays of strings.

### 2.6 Data pipeline

```
Google Sheet (database)  ──(Apps Script)──►  data.json  ──(semantic_clustering.py)──►  semantic_output/threshold_X/
                                                 │                                              │
                                                 ▼                                              ▼
                                           index.html                               research-explorer.html
```

#### Step 1: Google Sheet to `data.json` (Apps Script)

The database is this Google Sheet:

<https://docs.google.com/spreadsheets/d/1AdJkN4nyu5pZikwPwm1-mwDRmT76-woAZ_hqxoxe_ZA/edit?usp=sharing>

The sheet has an attached Apps Script (**Extensions > Apps Script** in Google Sheets) that automatically generates `data.json` from the sheet's rows in the format described in [Data model](#25-data-model-datajson). To update the website data:

1. Edit the professor data in the Google Sheet.
2. Let the Apps Script generate the new `data.json`.
3. Replace `data.json` in the repository root with the generated file, review the changes (`git diff data.json`), and commit.

Ask the project owner for edit access to the sheet and its Apps Script. If you change column names or the structure of the sheet, update the Apps Script so that the generated keys still match the ones the website expects.

#### Step 2: Semantic clustering (`semantic_clustering.py`)

```bash
pip install numpy scikit-learn sentence-transformers
python semantic_clustering.py --input data.json --output-dir semantic_output/threshold_0.675 --distance-threshold 0.675
```

How it works:

1. Collects every unique `research_keywords` and `potential_research_areas` string.
2. Embeds them with `sentence-transformers/all-mpnet-base-v2` (downloaded on first run; normalised embeddings).
3. Clusters the **keywords** with agglomerative clustering (cosine distance, average linkage) using `--distance-threshold`. A **higher threshold produces fewer, broader clusters**.
4. Names each cluster after its most central keyword (highest mean similarity to the other members).
5. For each **potential research area**, finds exact and semantically similar keywords (`--similarity-threshold`, default 0.50, at most `--top-k` 15) and the professors and research groups behind them.

Outputs per run:

| File | Content |
| --- | --- |
| `research_clusters.json` | Clusters: `cluster_id`, `name`, `keywords`, `professors`, counts. **Used by the Research Explorer.** |
| `research_topics.json` | Potential research areas with related keywords, professors and groups (not used by the UI yet). |
| `cluster_review.csv` | One row per keyword, for manual review in Excel. |
| `topic_match_review.csv` | One row per area/professor/keyword match, for manual review. |
| `analysis_metadata.json` | Parameters and summary counts. |

Compare runs with `python compare_clusters.py`. Current results:

| Distance threshold | Clusters | Singleton clusters |
| --- | --- | --- |
| 0.35 (root `semantic_output/`) | 348 | 258 |
| 0.45 | 262 | 150 |
| 0.55 | 186 | 86 |
| 0.65 | 104 | 28 |
| **0.675 (used in UI)** | **85** | **20** |
| 0.70 | 71 | 18 |
| 0.725 | 59 | 13 |
| 0.75 | 50 | 11 |

`0.675` was chosen as a balance between too many singleton clusters and overly broad, merged themes.

The results are **deterministic** for a fixed input, model and threshold, so cluster IDs (`C001`, ...) are stable between identical runs but **change whenever keywords change**. Every output has `review_status: "pending"`: semantic links are candidates and have not been reviewed by a person.

### 2.7 Common maintenance tasks

**Update professor data**
Edit the Google Sheet and regenerate `data.json` with its Apps Script (step 1). Avoid editing `data.json` by hand, because the next generated file will overwrite those changes. If `research_keywords` changed, re-run the clustering (step 2) so the Research Explorer stays consistent.

**Switch the Research Explorer to another clustering run**
Change `CLUSTERS_URL` near the top of the script in `research-explorer.html`, and update the subtitle text `Semantic research clusters (similarity threshold 0.675)` in the top bar.

**Add a new institute**
Add it to the professors' `inst` arrays. To place it in a category other than "Other", add its exact name to `INST_GROUPS` in `index.html`. For a clickable title link in the drawer, add it to `orgUrls`.

**Add a value to EU Research Topics / BMFTR Emerging / TUM Global Partners**
Add it to the professors in `data.json` **and** to the matching `*_ORDER` array in `index.html` (`EU_TOPIC_ORDER`, `BMFTR_ORDER`, `PARTNER_ORDER`). These arrays control the dropdown order. Check the `initialize*Dropdown` functions to see how values that are missing from the array are handled.

**Add a new filter category to the Network Map**
Follow an existing pattern end to end, for example the BMFTR one (search for `bmftr` / `BMFTR_KEY` in `index.html`):
1. Add a key constant, an order array, a style and a `state.activeX` set.
2. Add the dropdown markup in the filter bar and an `initializeXDropdown()` function, and call it in the `$.getJSON` callback.
3. Add the match check in **both** the AND and the OR branch of `updateGraph()`.
4. Add the node and edge creation block, a new `nodeType`, and a `category` entry.
5. Handle the new `nodeType` in the click handler so the drawer lists its members.
6. Add the field to `LIST_SECTIONS` in `assets/professor-profile.js` so it appears in profiles.

**Add a new department**
Add it to `DEPT_STYLE` in `assets/professor-profile.js` and `deptStyle` in `index.html`, add a toggle button in the Network Map filter bar, and add it to `DEPTS` / `DEPT_SORT` in `research-explorer.html`.

**Change department colours**
Colours are defined in two places that must stay in sync: `deptStyle` in `index.html` and `DEPT_STYLE` in `assets/professor-profile.js`. The inline button styles in the Network Map filter bar also hard-code them.
