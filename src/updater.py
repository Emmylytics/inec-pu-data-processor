from pathlib import Path

import pandas as pd
from openpyxl import load_workbook

# ============================================================
# PROJECT PATHS
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent

RAW_FOLDER = PROJECT_ROOT / "data" / "raw"
PROCESSED_FOLDER = PROJECT_ROOT / "data" / "processed"


# ============================================================
# COLUMNS THAT MUST REMAIN TEXT
# ============================================================

TEXT_COLUMNS = [
    "stateCode",
    "localGovtAreaCode",
    "regAreaWardISO3166Code",
    "regAreaWardRefID",
    "regAreaWardCode",
    "pollingUnitCode",
    "DELIMITATION",
    "RegAreaWardName",
    "pollingUnitName", 
    "REMARKS", 
]

# ============================================================
# MAIN FUNCTION
# ============================================================

def update_state(state: str):
    state = state.strip().upper()

    master_file = RAW_FOLDER / f"{state}.xlsx"
    scraper_file = PROCESSED_FOLDER / f"{state}_INEC_SCRAPED.xlsx"
    output_file = PROCESSED_FOLDER / f"{state}_UPDATED.xlsx"

    print("=" * 70)
    print(f"UPDATING: {state}")
    print("=" * 70)

    # ============================================================
    # CHECK FILES
    # ============================================================

    if not master_file.exists():
        print(f" Master file not found:\n{master_file}")
        return

    if not scraper_file.exists():
        print(f" Scraper file not found:\n{scraper_file}")
        return

    # ============================================================
    # LOAD MASTER (PREP - COMPLETE STRUCTURE)
    # ============================================================

    print("Loading MASTER file (PREP data)...")

    master_cols = pd.read_excel(master_file, nrows=0).columns.tolist()

    master_df = pd.read_excel(
        master_file,
        dtype={col: "string" for col in TEXT_COLUMNS if col in master_cols},
    )

    print(f"Master columns: {len(master_df.columns)}")
    print(f"Master rows: {len(master_df):,}")

    # ============================================================
    # LOAD SCRAPER (INEC - WARD, PU NAME, REMARKS)
    # ============================================================

    print("Loading SCRAPER file (INEC data)...")

    scraper_df = pd.read_excel(
        scraper_file,
        dtype={"DELIMITATION": "string"},
    )

    print(f"Scraper columns: {list(scraper_df.columns)}")
    print(f"Scraper rows: {len(scraper_df):,}")

    # ============================================================
    # RENAME SCRAPER COLUMNS TO MATCH MASTER
    # ============================================================

    scraper_df = scraper_df.rename(columns={
        "WARD": "RegAreaWardName",
        "INEC_PU_NAME": "pollingUnitName",
        "REMARKS": "REMARKS",
    })

    scraper_columns_to_keep = ["DELIMITATION", "RegAreaWardName", "pollingUnitName", "REMARKS"]
    scraper_df = scraper_df[scraper_columns_to_keep]

    print("\nScraper columns to merge:")
    print(f" {list(scraper_df.columns)}")

    # ============================================================
    # CLEAN DELIMITATION CODES
    # ============================================================

    print("\nCleaning DELIMITATION codes...")

    master_df["DELIMITATION"] = (
        master_df["DELIMITATION"]
        .astype("string")
        .str.strip()
        .str.replace(r'\.0$', '', regex=True)
    )

    scraper_df["DELIMITATION"] = (
        scraper_df["DELIMITATION"]
        .astype("string")
        .str.strip()
        .str.replace(r'\.0$', '', regex=True)
    )

    # Remove rows with missing DELIMITATION
    master_before = len(master_df)
    scraper_before = len(scraper_df)

    master_df = master_df.dropna(subset=["DELIMITATION"])
    scraper_df = scraper_df.dropna(subset=["DELIMITATION"])

    if len(master_df) < master_before:
        print(f"Removed {master_before - len(master_df)} rows with missing DELIMITATION from master")

    if len(scraper_df) < scraper_before:
        print(f"Removed {scraper_before - len(scraper_df)} rows with missing DELIMITATION from scraper")

    # Remove duplicates from scraper
    scraper_df = scraper_df.drop_duplicates(subset="DELIMITATION", keep="first")

    # ============================================================
    # ANALYZE OVERLAP
    # ============================================================

    master_codes = set(master_df["DELIMITATION"])
    scraper_codes = set(scraper_df["DELIMITATION"])

    matching_codes = master_codes & scraper_codes
    only_in_master = master_codes - scraper_codes
    only_in_scraper = scraper_codes - master_codes

    print(f"\nDELIMITATION Analysis:")
    print(f"Matching codes (to update): {len(matching_codes):,}")
    print(f"Only in master (PREP - keep as is): {len(only_in_master):,}")
    print(f"Only in scraper (NEW from INEC): {len(only_in_scraper):,}")

    # ============================================================
    # ADD NEW COLUMNS TO MASTER IF THEY DON'T EXIST
    # ============================================================

    if "RegAreaWardName" not in master_df.columns:
        master_df["RegAreaWardName"] = pd.NA
        print("Added RegAreaWardName column to master")
    
    if "pollingUnitName" not in master_df.columns:
        master_df["pollingUnitName"] = pd.NA
        print("Added pollingUnitName column to master")
    
    if "REMARKS" not in master_df.columns:
        master_df["REMARKS"] = pd.NA
        print("Added REMARKS column to master")

    # ============================================================
    # STRIP ALL EXISTING TEXT COLUMNS IN MASTER
    # ============================================================

    print("\nStripping whitespace from master columns...")
    
    # Strip all text columns in master
    for col in TEXT_COLUMNS:
        if col in master_df.columns:
            master_df[col] = master_df[col].astype(str).str.strip()
            master_df[col] = master_df[col].replace(['nan', 'None', 'NA', 'NaN'], pd.NA)
    
    # Strip additional columns if they exist
    if "localGovtAreaName" in master_df.columns:
        master_df["localGovtAreaName"] = master_df["localGovtAreaName"].astype(str).str.strip()
        master_df["localGovtAreaName"] = master_df["localGovtAreaName"].replace(['nan', 'None', 'NA', 'NaN'], pd.NA)
    
    if "STATE" in master_df.columns:
        master_df["STATE"] = master_df["STATE"].astype(str).str.strip()

    # ============================================================
    # STRIP SCRAPER COLUMNS
    # ============================================================

    print("Stripping whitespace from scraper columns...")
    
    # Strip all scraper columns
    for col in scraper_columns_to_keep:
        if col in scraper_df.columns:
            scraper_df[col] = scraper_df[col].astype(str).str.strip()
            scraper_df[col] = scraper_df[col].replace(['nan', 'None', 'NA', 'NaN'], pd.NA)

    # ============================================================
    # CREATE LGA LOOKUP FROM MASTER DATA
    # ============================================================

    print("\nBuilding LGA lookup from existing master data...")
    
    lga_lookup = {}
    if "localGovtAreaCode" in master_df.columns and "localGovtAreaName" in master_df.columns:
        # Ensure LGA codes and names are stripped
        master_df["localGovtAreaCode"] = master_df["localGovtAreaCode"].astype(str).str.strip()
        master_df["localGovtAreaName"] = master_df["localGovtAreaName"].astype(str).str.strip()
        
        lga_data = master_df[["localGovtAreaCode", "localGovtAreaName"]].dropna()
        for _, row in lga_data.iterrows():
            lga_lookup[row["localGovtAreaCode"]] = row["localGovtAreaName"]
        print(f"Found {len(lga_lookup):,} unique LGA code-name pairs")

    # ============================================================
    # CREATE SCRAPER LOOKUP
    # ============================================================

    print("\nCreating scraper lookup dictionary...")

    scraper_lookup = {}

    for _, row in scraper_df.iterrows():
        code = row["DELIMITATION"]
        
        # Ensure all values are stripped
        ward_name = row.get("RegAreaWardName", pd.NA)
        if not pd.isna(ward_name):
            ward_name = str(ward_name).strip()
            
        pu_name = row.get("pollingUnitName", pd.NA)
        if not pd.isna(pu_name):
            pu_name = str(pu_name).strip()
            
        remarks = row.get("REMARKS", pd.NA)
        if not pd.isna(remarks):
            remarks = str(remarks).strip()

        scraper_lookup[code] = {
            "RegAreaWardName": ward_name,
            "pollingUnitName": pu_name,
            "REMARKS": remarks,
        }

    # ============================================================
    # UPDATE EXISTING POLLING UNITS (MATCHING CODES)
    # ============================================================

    print(f"\nUpdating {len(matching_codes):,} existing polling units with INEC data...")

    updated_count = 0
    ward_changes = 0
    pu_name_changes = 0

    for idx in master_df.index:
        code = master_df.at[idx, "DELIMITATION"]

        if code not in scraper_lookup:
            continue

        scraper_data = scraper_lookup[code]
        
        # Check and update ward name (already stripped)
        master_ward = master_df.at[idx, "RegAreaWardName"] if "RegAreaWardName" in master_df.columns else pd.NA
        if not pd.isna(master_ward):
            master_ward = str(master_ward).strip()
            
        scraper_ward = scraper_data["RegAreaWardName"]

        if not pd.isna(scraper_ward):
            if not pd.isna(master_ward) and str(scraper_ward).strip() != str(master_ward).strip():
                ward_changes += 1
                print(f"Ward changed for {code}: '{master_ward}' → '{scraper_ward}'")
            
            master_df.at[idx, "RegAreaWardName"] = scraper_ward

        # Check and update PU name (already stripped)
        master_pu = master_df.at[idx, "pollingUnitName"] if "pollingUnitName" in master_df.columns else pd.NA
        if not pd.isna(master_pu):
            master_pu = str(master_pu).strip()
            
        scraper_pu = scraper_data["pollingUnitName"]

        if not pd.isna(scraper_pu):
            if not pd.isna(master_pu) and str(scraper_pu).strip() != str(master_pu).strip():
                pu_name_changes += 1
                print(f"PU name changed for {code}: '{master_pu}' → '{scraper_pu}'")
            
            master_df.at[idx, "pollingUnitName"] = scraper_pu

        # Update REMARKS with INEC remarks if available (already stripped)
        if not pd.isna(scraper_data["REMARKS"]):
            master_df.at[idx, "REMARKS"] = scraper_data["REMARKS"]

        updated_count += 1

    print(f"Updated {updated_count:,} polling units")
    if ward_changes > 0:
        print(f"Ward names changed for {ward_changes:,} polling units")
    if pu_name_changes > 0:
        print(f"PU names changed for {pu_name_changes:,} polling units")

    # ============================================================
    # KEEP PREP DATA THAT INEC COULDN'T LOAD
    # ============================================================

    print(f"Keeping {len(only_in_master):,} polling units from PREP (not found on INEC site)...")
    
    for idx in master_df.index:
        code = master_df.at[idx, "DELIMITATION"]
        if code in only_in_master:
            remarks = master_df.at[idx, "REMARKS"]
            if pd.isna(remarks) or str(remarks).strip() == "":
                master_df.at[idx, "REMARKS"] = "EXISTING PU"

    # ============================================================
    # ADD NEW POLLING UNITS FROM INEC
    # ============================================================

    print(f"Adding {len(only_in_scraper):,} new polling units from INEC...")

    if only_in_scraper:
        new_rows = []

        reference_row = master_df.iloc[0] if len(master_df) > 0 else None

        for code in only_in_scraper:
            scraper_data = scraper_lookup[code]

            new = {col: pd.NA for col in master_df.columns}

            # Set DELIMITATION (already stripped)
            new["DELIMITATION"] = code

            # Set ward and PU names from INEC (already stripped)
            new["RegAreaWardName"] = scraper_data["RegAreaWardName"]
            new["pollingUnitName"] = scraper_data["pollingUnitName"]
            
            # Set REMARKS - if empty, use "EXISTING PU"
            if pd.isna(scraper_data["REMARKS"]) or str(scraper_data["REMARKS"]).strip() == "":
                new["REMARKS"] = "EXISTING PU"
            else:
                new["REMARKS"] = scraper_data["REMARKS"]

            # ============================================================
            # EXTRACT LGA, WARD, AND PU CODES FROM DELIMITATION
            # ============================================================
            
            parts = str(code).split("-")
            
            if len(parts) >= 2:
                lga_code = parts[1].strip()
                
                if "localGovtAreaCode" in new:
                    new["localGovtAreaCode"] = lga_code
                
                if "localGovtAreaName" in new and lga_code in lga_lookup:
                    new["localGovtAreaName"] = lga_lookup[lga_code]

            if len(parts) >= 3:
                ward_code = parts[2].strip()
                
                if "regAreaWardCode" in new:
                    new["regAreaWardCode"] = ward_code

            if len(parts) >= 4:
                pu_code = parts[3].strip()
                
                if "pollingUnitCode" in new:
                    new["pollingUnitCode"] = pu_code

            if reference_row is not None:
                if "STATE" in master_df.columns:
                    new["STATE"] = reference_row["STATE"]
                if "stateCode" in master_df.columns:
                    new["stateCode"] = reference_row["stateCode"]

            new_rows.append(new)

        # Create DataFrame with same columns as master
        new_df = pd.DataFrame(new_rows, columns=master_df.columns)

        # Append to master
        master_df = pd.concat([master_df, new_df], ignore_index=True)

        print(f"Added: {len(new_rows):,} new polling units")

    # ============================================================
    # FINAL STRIP OF ALL TEXT COLUMNS (Catch any remaining whitespace)
    # ============================================================

    print("\nFinal stripping of all text columns...")
    
    for col in TEXT_COLUMNS:
        if col in master_df.columns:
            master_df[col] = master_df[col].astype(str).str.strip()
            master_df[col] = master_df[col].replace(['nan', 'None', 'NA', 'NaN'], pd.NA)
    
    # Strip additional columns
    if "localGovtAreaName" in master_df.columns:
        master_df["localGovtAreaName"] = master_df["localGovtAreaName"].astype(str).str.strip()
        master_df["localGovtAreaName"] = master_df["localGovtAreaName"].replace(['nan', 'None', 'NA', 'NaN'], pd.NA)
    
    if "STATE" in master_df.columns:
        master_df["STATE"] = master_df["STATE"].astype(str).str.strip()

    # ============================================================
    # SORT DELIMITATION NUMERICALLY
    # ============================================================

    print("\nSorting by DELIMITATION code...")

    def sort_key(value):
        if pd.isna(value):
            return (999999, 999999, 999999, 999999)
        try:
            parts = str(value).strip().split("-")
            return tuple(int(x) for x in parts[:4])
        except (ValueError, AttributeError):
            return (999999, 999999, 999999, 999999)

    master_df["_sort_key"] = master_df["DELIMITATION"].map(sort_key)
    master_df = master_df.sort_values("_sort_key").drop("_sort_key", axis=1)
    master_df = master_df.reset_index(drop=True)

    # ============================================================
    # REGENERATE SERIAL NUMBER
    # ============================================================

    if "S/N" in master_df.columns:
        master_df["S/N"] = range(1, len(master_df) + 1)
        print("Regenerated serial numbers")

    # ============================================================
    # FORCE TEXT COLUMNS
    # ============================================================

    print("Ensuring text columns remain as text...")

    for column in TEXT_COLUMNS:
        if column in master_df.columns:
            master_df[column] = master_df[column].astype("string")

    # ============================================================
    # SAVE EXCEL
    # ============================================================

    print(f"\nSaving updated file...")

    PROCESSED_FOLDER.mkdir(parents=True, exist_ok=True)

    master_df.to_excel(output_file, index=False)

    # ============================================================
    # FORCE EXCEL TEXT FORMAT
    # ============================================================

    print("Applying Excel text formatting to preserve leading zeros...")

    try:
        workbook = load_workbook(output_file)
        worksheet = workbook.active

        header_map = {}
        for cell in worksheet[1]:
            if cell.value:
                header_map[cell.value] = cell.column

        for column in TEXT_COLUMNS:
            if column not in header_map:
                continue

            col_num = header_map[column]

            for row in worksheet.iter_rows(
                min_row=2, min_col=col_num, max_col=col_num
            ):
                cell = row[0]
                cell.number_format = "@"
                if cell.value is not None:
                    cell.value = str(cell.value)

        workbook.save(output_file)
        print("Text formatting applied successfully")

    except Exception as e:
        print(f"Warning: Could not apply text formatting: {e}")

    # ============================================================
    # FINAL REPORT
    # ============================================================

    print("\n" + "=" * 70)
    print(f"✅ {state} UPDATE COMPLETED SUCCESSFULLY!")
    print("=" * 70)
    print(f"Total: {len(master_df):,} polling units")
    print(f"Updated: {updated_count:,} | Kept: {len(only_in_master):,} | New: {len(only_in_scraper):,}")
    if ward_changes > 0:
        print(f"Ward names changed: {ward_changes:,}")
    if pu_name_changes > 0:
        print(f"PU names changed: {pu_name_changes:,}")
    print(f"Output: {output_file}")
    print("=" * 70)

    return output_file

# ============================================================
# RUN PROGRAM
# ============================================================

if __name__ == "__main__":
    raise SystemExit("Run this module from main.py")