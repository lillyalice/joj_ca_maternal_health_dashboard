# Maternal Health Dashboard
### Black maternal health in Fresno County, California and the United States, built with Jewel of Justice

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://streamlit.io/)
[![Python 3.9+](https://img.shields.io/badge/Python-3.9+-3776AB?style=flat&logo=python&logoColor=white)](https://www.python.org/)
[![Community Partner](https://img.shields.io/badge/Partner-Jewel%20of%20Justice-4B2E58?style=flat)](https://jewelofjustice.com/)
[![Institution](https://img.shields.io/badge/Institution-UChicago%20Data%20Science%20Institute-800000?style=flat)](https://datascience.uchicago.edu/)

---

## Challenge Statement(s) Addressed 🎯

* **How might we fill the gaps** in CDC and statewide maternal health data, which often miss the lived experiences and environmental stressors faced by Black mothers?
* **How might we connect 10-year national health trends** (late prenatal care, rising gestational hypertension, and low birth weight) with county-level health and socioeconomic indicators across California?
* **How might we use Natural Language Processing (NLP)** to analyze community feedback, so the voices of Black mothers are heard alongside clinical data?
* **How might we give community organizations like Jewel of Justice** one easy-to-use, interactive place to explore this data and plan workshops, interventions, and advocacy?

---

## Project Description

Across the United States, Black mothers have the highest rates of health complications during pregnancy and childbirth. Our **10-year analysis (2014–2024) of national CDC natality data** shows that **about 1 in 3 adult Black mothers (about 34%) began prenatal care after the first trimester or not at all**, while their average age at birth rose by about 2 years.

Even when early prenatal care peaked at about 70% in 2021, **gestational hypertension among Black mothers nearly doubled, from 6.2% in 2014 to 11.9% in 2024**, and **low birth weight rose to 14.4% in 2024**. Throughout the decade, Black mothers trailed White and Asian mothers by about 12 percentage points in starting prenatal care in the first trimester.

These disparities echo what communities have said for generations: the healthcare system is not meeting the needs of Black mothers. The gap between access to care and health outcomes suggests that standard CDC and state datasets miss structural, social, and environmental factors that shape maternal wellbeing.

To help close these gaps, we built an **interactive Streamlit dashboard** that brings together:
1. **National CDC natality trends (2014–2024):** prenatal care timing, maternal hypertension and diabetes, birth outcomes, and maternal age, by race.
2. **California county map:** county-level indicators (preterm birth, low birth weight, poverty, diabetes, cardiovascular disease, and violent crime from 2016–2024), smoothed with empirical Bayes / regional shrinkage so smaller counties give more reliable rates.
3. **Community survey insights:** feedback from 18 community wellness sessions hosted by our community partner, **Jewel of Justice (JOJ)**, analyzed with NLP topic modeling.

By pairing county and national data with community voices, the dashboard helps show the lived realities behind the numbers and supports community-driven action.

---

## Research & Community Impact 💜

* **Lived experience alongside clinical data:** Clinical numbers alone do not tell the whole story. The dashboard places community feedback next to health data, because maternal outcomes are shaped by stress, provider bias, and access to care.
* **Supporting Jewel of Justice:** Jewel of Justice leads community workshops focused on self-care and wellness. The dashboard turns state and federal data into information JOJ can use to focus on specific regions (such as Fresno County and the Central Valley) and shape its workshops.
* **Regional advocacy:** By comparing each county with the statewide picture, advocates and health workers can see where maternal health resources, doula networks, and prenatal clinics are most needed.
* **Open access:** With an interactive interface and CSV downloads, researchers, policy analysts, doulas, and the public can explore the data without writing code.

---

## Key Findings 📈

### 1. National CDC Natality Trends for Black Mothers (2014–2024)
| Metric | 2014 | 2024 / Peak | What it shows |
| :--- | :---: | :---: | :--- |
| **Prenatal care started after the 1st trimester, or none** | about 34% | about 34% | **About 1 in 3 Black mothers** did not start prenatal care in the first trimester. |
| **Prenatal care started in the 1st trimester** | 66.4% | 70.1% (2021 peak), 65.5% (2024) | Black mothers trailed White and Asian mothers by **about 12 percentage points**. Gains through 2021 did not last. |
| **Gestational hypertension** | **6.2%** | **11.9%** | **Nearly doubled** over the 10 years. |
| **Low birth weight (<2,500 g)** | 13.0% | **14.4%** | Rose steadily, alongside the rise in hypertension. |
| **Average maternal age** | 27.2 years | **29.3 years** | Mothers are having children about 2 years later. |

Figures are for adult mothers (18+) from the CDC/NCHS natality files and match the dashboard's Time Series tab. Births with an unknown or unrecorded status are left out. This includes 2014–2015 births with no condition data, which were likely recorded on the older birth certificate form.

### 2. California County-Level Analysis & Regional Smoothing
* **Where disparities cluster:** Across California's 58 counties, preterm birth and low birth weight are highest in inland agricultural and lower-income regions, such as Fresno County and the Central Valley.
* **Regional shrinkage:** Small counties have few births, so their rates can swing a lot from noise, and public datasets often hide small counts. We used **regional shrinkage smoothing (empirical Bayes)**, pooling counties with their regional peers, to steady small-county rates while keeping real local differences.
* **Fresno County focus:** The dashboard highlights Fresno County, where high poverty, cardiovascular risk, and poor birth outcomes overlap with urgent community needs.

---

## Community Partnership & Qualitative NLP Pipeline 🗣️

```
   18 Community Sessions                     Data Pipeline                      Machine Learning & Evaluation
+---------------------------+       +-------------------------------+       +------------------------------------+
|  Jewel of Justice (JOJ)   |       | • Digital Transcription       |       | Model Benchmarking:                |
|  "Advancing Black Maternal| ----> | • Missing Entry Removal       | ----> |   - Latent Dirichlet Alloc. (LDA)  |
|  Self-Care & Wellness"    |       | • Preprocessing & Tokenization|       |   - BERTopic                       |
|  (18 Sessions / 2 Years)  |       | • Stopword & Lemmatization    |       |   - NMF                            |
+---------------------------+       +-------------------------------+       +-----------------+------------------+
                                                                                              |
                                                                                  Selected Model: LDA
                                                                              (Highest Coherence Score +
                                                                           Human Interpretability Alignment)
                                                                                              |
                                                                                              v
                                                                            +------------------------------------+
                                                                            | Qualitative Themes Extracted:      |
                                                                            | 1. Systemic & Clinical Barriers    |
                                                                            | 2. Holistic Self-Care & Mental Well|
                                                                            | 3. Community & Doula Support       |
                                                                            | 4. Workshop & Ecosystem Improvement|
                                                                            +------------------------------------+
```

### Stakeholder Overview: Jewel of Justice
Our community partner, **Jewel of Justice**, hosted **18 sessions over two years** on *"Advancing Black Maternal Self-Care and Wellness."* Participants included:
* Prenatal and postpartum mothers
* People planning a pregnancy
* Family members and caregivers
* Community agency representatives and maternal health practitioners

### Survey Data Collection & Preprocessing
After each session, participants filled out a survey about their experiences, what they took away from the workshop, their experiences with healthcare, and the changes they want to see. Responses were transcribed, standardized, and cleaned (handling missing values, normalizing text, and filtering noise) for topic modeling.

### NLP Model Selection: LDA vs. BERTopic vs. NMF
We compared three unsupervised topic models:
1. **LDA (Latent Dirichlet Allocation)**
2. **BERTopic (transformer-based clustering)**
3. **NMF (Non-negative Matrix Factorization)**

**Why we chose LDA:**
* **Coherence score:** Across several topic counts ($k$), LDA had the highest coherence score, meaning its topics were made of words that consistently belong together.
* **Human review:** We reviewed the outputs alongside our own reading of the responses. LDA gave the clearest topics that were most useful for community health work.

### Themes Found
* **Clinical barriers and bias:** Not being heard by healthcare providers, having pain dismissed, and difficulty getting first-trimester appointments.
* **Mental wellness and self-care:** The need for spaces where Black mothers can rest, practice self-care, and process stress.
* **Advocacy and peer support:** The role of doulas, community health workers, and family in advocating for mothers during labor and postpartum recovery.
* **Growing community programs:** Suggestions to reach more people, offer childcare, follow up after workshops, and bring community insights into policy.

---

## Dashboard Features 🖥️

The dashboard has three tabs.

### Map
* **County map (Streamlit + Apache ECharts):** California's 58 counties, shaded by the chosen variable, with zoom, pan, and hover tooltips.
* **Variable buttons:**
  * Preterm Birth Rate (smoothed)
  * Poverty Rate (ACS 5-Year Estimates)
  * Low Birth Weight Rate
  * Diabetes Prevalence
  * Cardiovascular Disease Rate (per 10,000)
  * Violent Crime Rate (per 100,000), with a year slider for 2016–2024
* **Fresno County and statewide numbers:** Beside the map, cards show Fresno County's value and statewide rank, plus the statewide average, highest, and lowest county.
* **County table and CSV download:** A ranked table of every county, which you can open below the map and download as a CSV.

### Time Series
Choose a topic, then a place (Fresno County, California, or the United States). Places without data for a topic are greyed out.
* **Maternal age:** how the age mix of mothers has shifted (Fresno County, California, and the U.S.), and average age by race (U.S.).
* **Hypertension and diabetes:** Medi-Cal and private insurance diagnosis rates (California, from DHCS), and diabetes, rates by age group, and hypertension by race (U.S.).
* **Prenatal care:** when prenatal care began, and first-trimester care by race (U.S.).

Each chart has an "About this chart" note explaining the data source and any births left out.

### Community Insights
Survey engagement, participant characteristics, and feedback from the Year 1 and Year 2 Jewel of Justice workshops. This tab is a private research preview: the survey files are confidential and are not included in this repository (see Getting Started).

The look and colors were designed with feedback from Jewel of Justice leadership, to match their branding.

---

## Tech Overview 💻

| Layer | Technologies / Tools | Description |
| :--- | :--- | :--- |
| **Frontend & UI** | `Streamlit`, `Streamlit-ECharts`, `Apache ECharts`, `HTML/CSS` | Interactive web interface with a county map, time series charts, custom tooltips, and a custom theme. |
| **Data Processing & Analytics** | `Python 3`, `Pandas`, `Requests` | Loading data, standardizing county FIPS codes, and calculating the numbers shown. |
| **Statistical Modeling** | Empirical Bayes / Regional Shrinkage Smoothing | Steadies small-county rates by pooling counties within California health regions. |
| **Natural Language Processing** | `LDA` (Scikit-Learn / Gensim), `BERTopic`, `NMF` | Topic modeling on transcribed workshop surveys, compared using coherence scores. |
| **Geospatial Boundaries** | Plotly GeoJSON (`geojson-counties-fips.json`) | County boundaries, filtered to California (`FIPS: 06xxx`). |
| **Primary Data Sources** | CDC/NCHS Natality Files (2014–2024)<br>CDPH Births by County (2014–2024)<br>DHCS Medi-Cal Birth Statistics (2014–2023)<br>U.S. Census ACS 5-Year Estimates (2024)<br>CalEnviroScreen 5.0<br>CA Department of Justice Violent Crime Statistics (2016–2024)<br>Jewel of Justice Community Survey Transcripts | National, state, county, and community data. |

---

## Project Structure 📁

```text
joj_ca_maternal_health_dashboard/
├── .streamlit/
│   └── config.toml                 # Theme colors (plum #7A3B69, lavender #F5EFF6)
├── app.py                          # Page setup, header, and the three tabs
├── style.css                       # Header, tab, and card styling
├── map_tab/                        # Map tab
│   ├── tab.py                      # Variable buttons, county map, Fresno and statewide numbers, county table
│   └── data.py                     # Data loading, FIPS formatting, and variable settings
├── time_series/                    # Time Series tab
│   ├── tab.py                      # Topic and place buttons
│   ├── data.py                     # Loads the CSVs in data/time_series/
│   └── charts/                     # One file per chart
├── community_insights/             # Community Insights tab
│   ├── tab.py                      # Survey charts
│   └── data.py                     # Loads the private survey files
├── data/
│   ├── map/
│   │   ├── dashboard_master.csv            # County-level master dataset (preterm, poverty, diabetes, CVD, LBW)
│   │   ├── ca_violent_crime_final.csv      # County violent crime rates with regional shrinkage (2016-2024)
│   │   ├── preterm_severity_county_final.csv # Preterm birth rates by severity (extremely, very, moderate/late)
│   │   └── ca_fips_spine.csv               # California FIPS codes and county names
│   └── time_series/
│       ├── california/             # CDPH births by age, DHCS Medi-Cal births
│       └── national/               # Monthly CDC natality summaries
├── scripts/                        # Rebuild the time series CSVs from the raw source files
├── jojLogo.png                     # Jewel of Justice logo
├── requirements.txt                # Python package dependencies
└── README.md
```

---

## Getting Started ⚙️

### Prerequisites
* Python 3.9 or higher
* `pip` and a virtual environment manager (`venv`)

### Installation & Local Setup

1. **Clone the repository:**
   ```bash
   git clone https://github.com/lillyalice/joj_ca_maternal_health_dashboard.git
   cd joj_ca_maternal_health_dashboard
   ```

2. **Create and activate a virtual environment:**
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate    # On Windows: .venv\Scripts\activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Launch the dashboard:**
   ```bash
   streamlit run app.py
   ```
   Open your browser at `http://localhost:8501`.

### Community Insights survey data (private)
The workshop surveys are confidential, so they are not in this repository. To see the Community Insights tab, put these two files in a `private_data/` folder at the top of the repository:
* `private_data/Year1 - Form Responses 1.csv`
* `private_data/Year2 - Form Responses 1.csv`

`private_data/` is listed in `.gitignore`, so the files will not be committed. Without them, the tab shows "Community Insights data is unavailable in this environment." Do not deploy the dashboard publicly with these files.

### Rebuilding the Time Series data
The CSVs in `data/time_series/` are small summaries of much larger raw files that are not committed. You only need to rebuild them if the source data changes.

* **United States (CDC/NCHS natality files):** download `Nat2014us.zip` through `Nat2024us.zip` into one folder, then run:
  ```bash
  python scripts/build_national_data.py <folder with the Nat zip files>
  ```
* **California (CDPH and DHCS):**
  ```bash
  python scripts/build_time_series_data.py <CDPH births CSV> <DHCS t10 CSV>
  ```

---

## Future Directions & Next Steps 🚀

* **More community survey data:** Partnering with more maternal health nonprofits, birth justice groups, and hospital task forces across California to collect more workshop surveys.
* **Social listening:** An NLP pipeline to follow public conversation about maternal health on social platforms and community forums.
* **Risk forecasting:** Models that estimate how county-level risk may change as socioeconomic and environmental conditions change.
* **More states:** Expanding beyond California to other states with large racial gaps in maternal health.

---

## Conclusion 🌟

> *"We use community voices alongside county and national data so that the lived experiences of Black mothers carry weight next to clinical numbers."*

Clinical charts alone cannot explain the maternal health crisis. By combining 10 years of CDC data, county-level analysis, and topic modeling of community feedback, this project aims to support advocacy, accountability, and birth justice.

---

## Research Program & Acknowledgments 🏛️

* **Program:** Data Science for Social Impact (DSSI) Summer Program
* **Academic & Research Institution:** [University of Chicago Data Science Institute (DSI)](https://datascience.uchicago.edu/)
* **Community Partner:** [Jewel of Justice (JOJ)](https://jewelofjustice.com/), with special thanks to its leadership for their guidance, access to the workshop surveys, and weekly design reviews.

### Project Checklist 🏁
- [x] 10-year national CDC natality trend analysis (2014–2024)
- [x] California county health, crime, and demographic data combined
- [x] Empirical Bayes / regional shrinkage smoothing for small counties
- [x] NLP pipeline and model comparison (LDA vs. BERTopic vs. NMF with coherence scores)
- [x] Interactive Streamlit + Apache ECharts dashboard with a Fresno County focus
- [x] Time Series tab with Fresno County, California, and national trends
- [x] Weekly feedback sessions with Jewel of Justice leadership
- [x] Documentation and open-source release

---

## Contributors ✨
* **Lilly Weaver** ([The University of Texas at San Antonio](https://www.linkedin.com/in/lilly-weaver-198839241/))
* **Mali Glemaud-Thesee** ([Morehouse College](https://www.linkedin.com/in/maligt/))
* **Edward Sie** ([Howard University](https://www.linkedin.com/in/edward-kofi-sie/))
* **Peace Amichoh** ([Prairie View A&M University](https://www.linkedin.com/in/peace-fri-amichoh/))
* **Christyana Walker** ([Spelman College](https://www.linkedin.com/in/christyanawalker/))

## Community Insights — Aggregate Data Architecture

The Community Insights dashboard uses precomputed aggregate
statistics rather than individual survey responses.

### Data privacy

- Original survey CSV files remain in the ignored private_data directory.
- Individual feedback text and survey records are not published.
- Public deployment uses reviewed aggregate statistics stored in
  data/community_insights/aggregates.json.
- Category labels and small-group statistics require disclosure review
  before publication.

### Generate local aggregate statistics

From the repository root, run:

    python scripts/build_community_insights.py

This generates private_data/aggregates_review.json for local review.

### Local research preview

    COMMUNITY_INSIGHTS_PREVIEW=1 streamlit run app.py --server.address 127.0.0.1

### Production deployment

    streamlit run app.py

Production mode reads approved aggregate statistics only.
Confidential survey files are not required at runtime.
