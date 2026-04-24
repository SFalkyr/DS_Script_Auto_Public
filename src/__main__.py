import playwright
from playwright.sync_api import sync_playwright
from seleniumbase import sb_cdp
from seleniumbase import Driver
import time
import asyncio
from pathlib import Path
from config import CONFIG
from ds import *
from ds import ds


PROFILE = str(Path("../Profiles/ds_profile").resolve())
captcha_test = "https://seleniumbase.io/apps/turnstile"

def main(account_key="account2"):
    try:
        acc = CONFIG["accounts"][account_key]
        sb = sb_cdp.Chrome(proxy=acc["proxy"], user_data_dir=acc["profile"], uc=True, headed=True, use_chromium=True, chromium_args="--no-sandbox,--disable-dev-shm-usage,--disable-gpu,--password-store=basic")
        #sb = sb_cdp.Chrome()
        sb.open("https://api.ipify.org")
        endpoint_url = sb.get_endpoint_url()
        # setup proxy and other inits
        with sync_playwright() as p:
            browser = p.chromium.connect_over_cdp(endpoint_url)
            context = browser.contexts[0]
            page = context.new_page()
            if len(context.pages) > 1:
                context.pages[0].close()
                #just logic loops and functions no code
            #create ds session:
            ds_acc = ds(acc,page, sb)
            ds_acc.open_ds()
            ds_acc.login_if_needed("252")
            page.wait_for_timeout(random.uniform(0.4, 0.6))
            ds_acc.ds_bot_prot()
            for Dorf in acc["Dorf"]:
                ds_acc = ds(acc, page, sb)
                #ds_acc.get_dorf_stats(Dorf)
                page.wait_for_timeout(random.uniform(0.2, 0.35))
                if Dorf in acc["Deff_Dorf"]:
                    x = ds_acc.ds_bot_prot()
                    ds_acc.prod_trups_d(Dorf)
                elif Dorf in acc["Off_Dorf"]:
                    x = ds_acc.ds_bot_prot()
                    ds_acc.prod_trups_a(Dorf)
                page.wait_for_timeout(random.uniform(3, 6))
            ds_acc.ds_bot_prot()
            page.wait_for_timeout(random.uniform(0.2, 0.35))
            ds_acc.farm_god()
            ds_acc.farm_runs()
    except KeyboardInterrupt:
        print("Stopping...")
    finally:
        if sb is not None:
            sb.driver.stop()

print("run over...")

if __name__ == "__main__":
    main()

