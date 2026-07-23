import asyncio

from scraper import scrape_state
from updater import update_state


# ============================================================
# MAIN PIPELINE
# ============================================================

async def main():

    print("=" * 70)
    print("INEC POLLING UNIT PIPELINE")
    print("=" * 70)

    state = input(
        "\nEnter state: "
    ).strip()

    print("\n" + "=" * 70)
    print("STEP 1: SCRAPING INEC WEBSITE")
    print("=" * 70)

    await scrape_state(state)

    print("\n" + "=" * 70)
    print("STEP 2: UPDATING MASTER FILE")
    print("=" * 70)

    update_state(state)

    print("\n" + "=" * 70)
    print("PIPELINE COMPLETED SUCCESSFULLY")
    print("=" * 70)


# ============================================================
# RUN PROGRAM
# ============================================================

if __name__ == "__main__":

    asyncio.run(main())