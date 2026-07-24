# INEC Polling Unit Data Processor

A Python-based data pipeline for scraping, validating, updating, and synchronizing Nigeria's INEC Polling Unit database with existing master datasets.

## 📋 Overview

The INEC Polling Unit Data Processor automates the process of maintaining an up-to-date polling unit database by combining official INEC data with an existing master dataset.

The pipeline:

1. Scrapes polling unit information directly from the official INEC Polling Unit Locator.
2. Compares scraped records against an existing master dataset using DELIMITATION codes.
3. Updates polling unit, ward, and LGA names where official changes exist.
4. Detects and appends newly created polling units.
5. Preserves existing administrative information and metadata from the master dataset.
6. Exports a clean, Excel-ready dataset while preserving text formatting and leading zeros.

---

## 🚀 Features

- Automated scraping from the official INEC Polling Unit Locator
- Delimitation-code based record matching
- Intelligent synchronization with master datasets
- Automatic detection of newly created polling units
- Preservation of existing administrative metadata
- Excel export with preserved text formatting and leading zeros
- Numeric sorting of polling unit delimitation codes
- Modular architecture for easy maintenance and future expansion

---

## 📁 Project Structure

```text
INEC_PU_Remark_Updater/
│
├── data/
│   ├── raw/                  # Original state master datasets
│   └── processed/            # Scraped and updated outputs
│
├── src/
│   ├── main.py               # Pipeline entry point
│   ├── scraper.py            # INEC web scraper
│   ├── updater.py            # Data merge & update engine
│   └── __init__.py
│
├── requirements.txt
├── .gitignore
└── README.md
```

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

- Scrape polling unit data
- Update existing records
- Append newly created polling units
- Export updated Excel files into the `data/processed` directory

---

## 🛠 Technologies Used

- Python
- Pandas
- Playwright
- OpenPyXL

---

## 📌 Future Improvements

- Parallel state processing
- Command-line interface (CLI)
- Logging system
- Progress indicators
- Automatic retry handling
- Unit testing
- Continuous Integration (GitHub Actions)

---

## 📄 License

This project is licensed under the MIT License.
