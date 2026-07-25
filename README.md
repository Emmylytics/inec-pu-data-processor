#  INEC Polling Unit Data Processor

An automated ETL pipeline for scraping, updating, and synchronizing Nigeria's INEC polling unit records with existing master data.

---

## 📋 Overview

The INEC Polling Unit Data Processor automates the process of maintaining up-to-date polling unit records by integrating official INEC data with existing master data.


This tool processes INEC (Independent National Electoral Commission) polling unit data by:

1. **Scraping** polling unit data from the INEC Polling Unit Locator.
2. **Synchronizing** existing master records with the latest INEC data.
3. **Appending** newly created polling units while preserving existing master data.

---

## 🚀 Features

- Scrapes polling unit data from the INEC Polling Unit Locator
- Updates existing polling unit records
- Detects and appends new polling units
- Preserves master data during updates
- Matches records using DELIMITATION codes
- Exports updated Excel files with preserved text formatting

---

## ⚙️ Installation

Clone the repository:

```bash
git clone https://github.com/Emmylytics/inec-pu-data-processor.git
cd inec-pu-data-processor
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Install the Playwright browser:

```bash
playwright install chromium
```

---

## ▶️ Usage

Run the complete pipeline:

```bash
python src/main.py
```
The pipeline will:

- **Scrape** polling unit data
- **Update** existing records
- **Append** newly created polling units
- **Export** updated Excel files into the `data/processed` directory

---

## 🛠 Tools & Technologies Used

- Python
- Pandas
- Playwright
- OpenPyXL

--- 

## 📁 Project Structure

```text
INEC_PU_DATA_PROCESSOR/
│
├── src/
│   ├── scraper.py
│   ├── updater.py
│   └── main.py
│
├── .gitignore
├── requirements.txt
└── README.md
```

---

## 📥 Data Source

Independent National Electoral Commission (INEC)

Polling Unit Locator:
https://inecnigeria.org/polling-units/

---

## 👤 Author

**Emmanuel Achugo**  
Data Analyst | Machine Learning & Predictive Analytics
