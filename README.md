# Measuring the Reliability of HTTP Freshness Signals (Cache-Control, ETag, Last-Modified) Against Observed Web Content Changes

CSCI 5360 Web Technologies, Fall 2026 · Blue Track (Research) 

This project downloaded the same public web resources every 4 hours for 21 days, recorded their
HTTP freshness signals (Cache-Control, ETag, Last-Modified), detected when their content really
changed, measured how often the signals were wrong, and simulated what wrong signals cost caches
and crawlers.

* **Live dashboard:** [Open the dashboard](https://nahian1504.github.io/Measuring-the-Reliability-of-HTTP-Freshness-Signals-Against-Observed-Web-Content-Changes/results/final/dashboard.html)
* **Commit to grade:** the commit with the tag `final` (on GitHub: Code → Tags → final)
  
## Poster

Download: [PDF](poster/Tasnim_Nahian_poster.pdf) · [PowerPoint](poster/Tasnim_Nahian_poster.pptx)

## How the data was collected

Collection ran on an Azure student VM (Ubuntu 24.04, West US 2) from Nov 7 to Nov 28, 2026.
cron ran `python run.py collect` every 4 hours and `python run.py collect --hourly` every hour.
The database was then copied to a laptop for the analysis.

## Results (21.7 days, Nov 7–28, 2026)

2,000 sites · 11,441 resources · 1,609,256 fetches · 131 rounds · 96.4% of fetches OK · 0 missed rounds

**Research questions**

| Research question | Result |
|---|---|
| **RQ1:** How often is each signal wrong? | Last-Modified changed with no real change in 13.8% of pairs, ETag changed while the body stayed the same in 4.9%, and 4.6% of pairs changed before their Cache-Control lifetime ended. |
| **RQ2:** How much byte-level change is meaningful? | Only 10.6%, 11.7% and 12.6% of HTML byte changes changed the main text, for θ = 0.90, 0.95 and 0.98. Homepages had the most meaningful changes (20.0%) and articles the fewest (6.3%) at θ = 0.95. |
| **RQ3:** What do wrong signals cost? | At the same cost, the change-rate estimator (c, d) was never more stale than obeying headers (a). See the table below. |

**RQ3 staleness** (% of test time out of date) of each policy at the same cost, on held-out days 15–21:

| group | requests/day | (a) obey headers | (b) fixed | (c) Poisson | (d) hybrid |
|---|---|---|---|---|---|
| fingerprinted | 1.683 | 1.9 | 1.0 | 0.5 | 0.5 |
| html | 5.607 | 4.1 | 4.0 | 3.8 | 3.8 |
| other | 2.910 | 3.8 | 4.1 | 2.7 | 2.8 |

**Figures** (same as on the poster)

<p>
<img src="images/rq1_errors.png" width="49%" alt="RQ1 error rates">
<img src="images/early_change.png" width="49%" alt="Early change by type">
</p>

*Left: RQ1, how often each signal is wrong (lines are 95% site-level bootstrap intervals).
Right: H1, share of pairs that changed before their Cache-Control lifetime ended. Static files
almost never change early, but HTML often does.*

<p>
<img src="images/rq2_meaningful.png" width="49%" alt="RQ2 meaningful change">
<img src="images/categories.png" width="49%" alt="Pair categories">
</p>

*Left: RQ2, share of HTML byte changes that are meaningful, far below the 50% in H2.
Right: pair categories by type. Noisy Last-Modified is the most common problem.*

<p align="center">
<img src="images/rq3_equal_cost.png" width="60%" alt="RQ3 equal cost">
</p>

*RQ3: staleness of each policy at the same cost as "obey headers". The estimator (c, d) is never worse.*

**Hypotheses**

| Hypothesis | Result | Verdict |
|---|---|---|
| **H1:** Over half of Last-Modified values on dynamic HTML are uninformative, while fingerprinted files change within their lifetime less than 1% of the time. | Fingerprinted files changed early only 0.7% of the time, but Last-Modified was uninformative for only 15–25% of HTML. | Partly supported |
| **H2:** Less than half of byte-level HTML changes are meaningful. | Only 11.7% of HTML byte changes were meaningful (θ = 0.95). | Supported |
| **H3:** At equal cost, the change-rate estimator gives lower staleness than header policies for HTML, but not for fingerprinted files. | The estimator was never worse than obeying headers. The gain was small for HTML and largest for fingerprinted files. | Partly supported |

All final tables and the dashboard are in `results/final/`.

## How to reproduce the results

You need Python 3.12, Git, and about 5 GB of free disk space.

1. Clone the repository:
   ```bat
   git clone https://github.com/Nahian1504/Measuring-the-Reliability-of-HTTP-Freshness-Signals-Against-Observed-Web-Content-Changes.git
   cd Measuring-the-Reliability-of-HTTP-Freshness-Signals-Against-Observed-Web-Content-Changes
   ```
2. Create and turn on a virtual environment (macOS/Linux: `python3.12 -m venv .venv` and `source .venv/bin/activate`):
   ```bat
   py -3.12 -m venv .venv
   .venv\Scripts\activate
   ```
3. Install the libraries:
   ```bat
   python -m pip install -r requirements.txt
   ```
4. Run the tests:
   ```bat
   python run.py test
   ```
   **Expected:** `108 passed`, no failures. The tests use a local test server that serves known
   changes and faults (bad headers, 503, timeouts, 429, robots.txt).
5. Download `freshness.zip` from the [v1.0 release](https://github.com/Nahian1504/Measuring-the-Reliability-of-HTTP-Freshness-Signals-Against-Observed-Web-Content-Changes/releases/tag/v1.0) and unzip it into the `data/` folder, so the file is `data/freshness.db`.
6. Compute the results (RQ1, RQ2 and RQ3):
   ```bat
   python run.py all --db data/freshness.db --out results/check
   ```
   **Expected:** `results/check/summary.txt` shows 2,000 sites, 1,609,256 fetches and 21.7 days.
7. Build the dashboard:
   ```bat
   python run.py dashboard --db data/freshness.db --out results/check
   ```
8. Open `results/check/dashboard.html` in a browser. **Expected:** the same numbers as the live
   dashboard and the files in `results/final/`.

Without the database, `python run.py demo --db data/demo.db` runs every step on fake data and
writes the outputs into `results/demo/`.

### Main table and figure

* **Inputs:** `data/freshness.db` (step 5) and the settings in `config.yaml` (Tranco list Q2VV4, seed 42, 4-hour interval, θ).
* **Command:** step 6.
* **Main table:** `results/check/rq3_equal_cost.csv`. It should match the RQ3 table in Results above.
* **Main figure:** `results/check/figures/staleness_cost.png` (RQ3 staleness vs. cost for the four policies).

## Project layout

```
config.yaml            all settings
run.py                 one entry point for every step
collect.bat            Windows Task Scheduler: 4-hour round
collect_hourly.bat     Windows Task Scheduler: hourly round
status.bat             double-click to check collection
freshness/
  sampler.py   M1  site sampler (Tranco, robots.txt, resource discovery)
  fetcher.py   M2  polite fetcher (aiohttp, 50 at once, 1 per site, 2 s gap)
  parser.py    M3  header parser (Cache-Control, ETag, dates, RFC 9111 lifetime)
  detector.py  M4  meaningful-change detector (trafilatura + 5-word-shingle MinHash)
  pairs.py     M5  signal classifier (flags B, M, E, L and the Table 1 categories)
  analysis.py  M5  analyzer (RQ1, RQ2, bootstrap intervals, figures)
  simulator.py M6  trace simulator (four policies, staleness and cost)
  dashboard.py T5  results dashboard (one self-contained HTML file)
  testserver.py M7 local test server
  db.py            SQLite schema
tests/               all tests (pytest)
data/                database (download from the v1.0 release)
results/final/       final tables, figures and dashboard
poster/              poster (PDF, PowerPoint, preview image)
images/              figures used in this README
```

## AI use

Claude (Anthropic) was used to brainstorm, fix bugs, produce some part of the code, and set up Azure data collection.

## Ethics

The crawler identifies itself with a user agent that links to this repository, obeys robots.txt
(re-checked daily), sends at most one request at a time per site with a 2-second gap, and does not
bypass bot protection. Sites that ask to be excluded are added to `blocked_domains` in `config.yaml`.
The published database contains headers, hashes and metrics, not page text.
