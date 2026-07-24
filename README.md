# INEC Polling Unit Data Processor

A data pipeline for scraping, updating, and synchronizing Nigeria's INEC polling unit records with existing master data.

## 📋 Overview

The INEC Polling Unit Data Processor automates the process of maintaining up-to-date polling unit records by integrating official INEC data with existing master data.

The pipeline:

This tool processes INEC (Independent National Electoral Commission) polling unit data by:

1. **Scraping** polling unit data from the INEC Polling Unit Locator.
2. **Synchronizing** existing master records with the latest INEC data.
3. **Appending** newly created polling units while preserving existing master data.

## 🚀 Features

- Scrapes polling unit data from the INEC Polling Unit Locator
- Updates existing polling unit records
- Detects and appends new polling units
- Preserves master data during updates
- Matches records using DELIMITATION codes
- Exports updated Excel files with preserved text formatting

