import asyncio
from pathlib import Path

import pandas as pd
from playwright.async_api import async_playwright


# ============================================================
# CONFIGURATION
# ============================================================

URL = "https://inecnigeria.org/polling-units/"

PROJECT_ROOT = Path(__file__).resolve().parent.parent

PROCESSED_FOLDER = (
    PROJECT_ROOT
    / "data"
    / "processed"
)

# ============================================================
# MAIN SCRAPER
# ============================================================

async def scrape_state(state: str):

    state = state.strip().upper()

    output_file = (
        PROCESSED_FOLDER
        / f"{state}_INEC_SCRAPED.xlsx"
    )

    async with async_playwright() as p:

        browser = await p.chromium.launch(headless=True)

        context = await browser.new_context(
            ignore_https_errors=True
        )

        page = await context.new_page()

        # Increase Playwright timeouts
        page.set_default_timeout(120000)  # Increased to 2 minutes
        page.set_default_navigation_timeout(120000)

        print("=" * 70)
        print(f"OPENING INEC POLLING UNIT LOCATOR: {state}")
        print("=" * 70)

        try:
            await page.goto(
                URL,
                wait_until="domcontentloaded",
                timeout=60000
            )
        except Exception as e:
            print(f"Error loading page: {e}")
            await browser.close()
            raise

        # ============================================================
        # WAIT FOR STATE DROPDOWN TO BE FULLY LOADED
        # ============================================================

        print("Waiting for page to fully load...")
        
        try:
            await page.wait_for_selector("#statePoll", state="visible", timeout=30000)
            await page.wait_for_timeout(2000) 
            
            has_options = await page.evaluate("""
                () => {
                    const select = document.querySelector('#statePoll');
                    return select && select.options.length > 1;
                }
            """)
            
            if not has_options:
                print("State dropdown not populated, reloading page...")
                await page.reload(wait_until="domcontentloaded")
                await page.wait_for_timeout(3000)
                
                await page.wait_for_selector("#statePoll", state="visible", timeout=30000)
                
        except Exception as e:
            print(f"Error waiting for state dropdown: {e}")
            try:
                await page.wait_for_function("""
                    () => {
                        const select = document.querySelector('#statePoll');
                        return select && select.options.length > 1;
                    }
                """, timeout=30000)
            except Exception as e2:
                print(f"Failed to load state dropdown: {e2}")
                await browser.close()
                raise

        # ----------------------------------------------------
        # SELECT STATE
        # ----------------------------------------------------

        try:
            state_upper = state.upper()
            
            state_options = await page.locator("#statePoll option").evaluate_all(
                """
                options => options.map(option => ({
                    text: option.innerText.trim(),
                    value: option.value
                }))
                """
            )
            
            print(f"Available states: {[opt['text'] for opt in state_options[:5]]}...")
            
            matching_state = None
            for opt in state_options:
                if opt["text"].strip().upper() == state_upper:
                    matching_state = opt["text"]
                    break
            
            if matching_state:
                await page.locator("#statePoll").select_option(label=matching_state)
                print(f"Selected state: {matching_state}")
            else:
                await page.locator("#statePoll").select_option(value=state_upper)
                print(f"Selected state by value: {state_upper}")
                
        except Exception as e:
            print(f"Error selecting state: {e}")
            await browser.close()
            raise ValueError(f"'{state}' is not a valid INEC state.")

        # Wait for LGA dropdown to populate
        await page.wait_for_timeout(3000)

        # ----------------------------------------------------
        # GET LGAs
        # ----------------------------------------------------

        try:
            await page.wait_for_function("""
                () => {
                    const lga = document.querySelector("#lgaPoll");
                    return lga && lga.options.length > 1;
                }
            """, timeout=30000)
        except Exception as e:
            print(f"Error waiting for LGA dropdown: {e}")
            await browser.close()
            raise

        lga_options = await page.locator("#lgaPoll option").evaluate_all(
            """
            options => options.map(option => ({
                text: option.innerText.trim(),
                value: option.value
            }))
            """
        )

        lgas = []

        for option in lga_options:
            lga = option["text"].strip()
            if lga and lga.upper() != "CHOOSE LGA":
                lgas.append(lga)

        print(f"\nFound {len(lgas)} LGAs.")

        all_results = []

        # ====================================================
        # LOOP THROUGH LGAs
        # ====================================================

        for lga_number, lga in enumerate(
            lgas,
            start=1
        ):

            print(
                f"\n[{lga_number}/{len(lgas)}] "
                f"LGA: {lga}"
            )

            # Select LGA with retry
            for attempt in range(3):
                try:
                    await page.locator("#lgaPoll").select_option(label=lga)
                    break
                except Exception as e:
                    if attempt == 2:
                        print(f"Error selecting LGA {lga} after 3 attempts: {e}")
                        continue
                    await page.wait_for_timeout(1000)

            # Wait for ward dropdown to populate
            try:
                await page.wait_for_function("""
                () => {
                const ward = document.querySelector("#wardPoll");
                return ward && ward.options.length > 1;
                    }
                """, timeout=30000
                )
            except Exception as e:
                print(f"    Ward dropdown not populated for LGA {lga}: {e}")
                continue

            # ------------------------------------------------
            # GET WARDS
            # ------------------------------------------------

            ward_options = await page.locator("#wardPoll option").evaluate_all(
                """
                options => options.map(option => ({
                    text: option.innerText.trim(),
                    value: option.value
                }))
                """
            )

            wards = []

            for option in ward_options:
                ward = option["text"].strip()
                if ward and ward.upper() != "CHOOSE WARD":
                    wards.append(ward)

            print(f"    Found {len(wards)} wards.")
            if wards:
                for w in wards[:5]:
                    print(f"        - {w}")
                if len(wards) > 5:
                    print(f"        ... and {len(wards) - 5} more")

            # =================================================
            # LOOP THROUGH WARDS
            # =================================================

            for ward_number, ward in enumerate(wards, start=1):

                print(
                    f"    [{ward_number}/{len(wards)}] Ward: {ward}"
                )

                try:
                    # Select ward
                    await page.locator("#wardPoll").select_option(label=ward)
                    await page.wait_for_timeout(500)

                    # Click search button
                    await page.locator("#search_poll_btn").click()

                    # Wait for results to appear - try multiple times
                    table_found = False
                    for attempt in range(3):
                        try:
                            await page.locator("table").wait_for(
                                state="visible", timeout=15000
                            )
                            table_found = True
                            break
                        except Exception:
                            if attempt < 2:
                                await page.wait_for_timeout(2000)
                                continue
                            else:
                                print("        No results table found after retries.")
                                break

                    if not table_found:
                        continue

                    # =================================================
                    # HANDLE PAGINATION
                    # =================================================

                    current_page = 1
                    ward_total = 0
                    max_pages = 50  # Safety limit

                    while current_page <= max_pages:
                        print(f"        Scraping page {current_page}...")

                        # ------------------------------------------------
                        # EXTRACT TABLE ROWS FROM CURRENT PAGE
                        # ------------------------------------------------

                        try:
                            rows = page.locator("table tr")
                            page_count = 0

                            for row_number in range(1, await rows.count()):
                                row = rows.nth(row_number)
                                cells = row.locator("td")

                                values = []
                                for cell_number in range(await cells.count()):
                                    value = await cells.nth(cell_number).inner_text()
                                    values.append(value.strip())

                                if len(values) == 3:
                                    all_results.append(
                                        {
                                            "STATE": state,
                                            "LGA": lga,
                                            "WARD": ward,
                                            "DELIMITATION": values[0],
                                            "INEC_PU_NAME": values[1],
                                            "REMARKS": values[2],
                                        }
                                    )
                                    page_count += 1

                            ward_total += page_count
                            print(f"        Found {page_count} PUs on page {current_page}")

                        except Exception as e:
                            print(f"        Error extracting data: {e}")
                            break

                        # ------------------------------------------------
                        # CHECK FOR NEXT PAGE
                        # ------------------------------------------------

                        try:
                            pagination_exists = await page.locator("div.dataTables_paginate").count() > 0
                            
                            if not pagination_exists:
                                break
                            
                            next_button = page.locator(
                                "a.next:not([style*='display: none'])"
                            ).or_(page.locator(
                                "a[aria-label='Next']:not([style*='display: none'])"
                            ))
                            
                            next_exists = await next_button.count() > 0
                            
                            if not next_exists:
                                break
                            
                            is_next_visible = await next_button.first.is_visible()
                            
                            if not is_next_visible:
                                break
                            
                            is_disabled = await next_button.first.get_attribute("disabled") is not None
                            if is_disabled:
                                break
                            
                            class_attribute = await next_button.first.get_attribute("class")
                            if class_attribute and "disabled" in class_attribute:
                                break
                            
                            # Click next button with retry
                            for click_attempt in range(3):
                                try:
                                    await next_button.first.click()
                                    break
                                except Exception:
                                    if click_attempt == 2:
                                        raise
                                    await page.wait_for_timeout(1000)
                            
                            await page.wait_for_timeout(2000)
                            await page.locator("table").wait_for(state="visible", timeout=10000)
                            current_page += 1
                            
                        except Exception as e:
                            print(f"        No more pages or error: {e}")
                            break

                    print(f"        Total PUs for this ward: {ward_total}")

                except Exception as e:
                    print(f"        Error processing ward {ward}: {e}")
                    continue

        await browser.close()

    # ========================================================
    # CREATE DATAFRAME
    # ========================================================

    inec_df = pd.DataFrame(all_results)

    # Preserve delimitation codes as text
    if not inec_df.empty:
        inec_df["DELIMITATION"] = inec_df["DELIMITATION"].astype("string")

    # ========================================================
    # SAVE RESULTS
    # ========================================================

    PROCESSED_FOLDER.mkdir(parents=True, exist_ok=True)

    inec_df.to_excel(output_file, index=False)

    print("\n" + "=" * 70)
    print("SCRAPING COMPLETE")
    print("=" * 70)

    print(f"Total polling units scraped: {len(inec_df)}")
    print("Output saved to:")
    print(output_file)

    return output_file

# ============================================================
# RUN PROGRAM
# ============================================================

if __name__ == "__main__":

    raise SystemExit("Run this module from main.py")