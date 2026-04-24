from os import link

import playwright
from playwright.sync_api import sync_playwright
from seleniumbase import sb_cdp
import time
import asyncio
from pathlib import Path
from config import CONFIG
from config import CONFIG
import re
import datetime
from datetime import datetime,timedelta
import random

class ds:
    def __init__(self, account, page, sb):
        self.account = account
        self.page = page
        self.sb = sb
        self.target_list = self.account["target_list"]

        self.dorf_stats = {
            "holz": 0,
            "lehm": 0,
            "eisen": 0,
            "speer": 0,
            "schwert": 0,
            "axt": 0,
            "spy": 0,
            "lkav": 0,
            "skav": 0,
            "snob": 0,
            "ram": 0,
            "kat": 0,
        }
        self.ids = {
            "holz": "wood",
            "lehm": "stone",
            "eisen": "iron",
            "speer": "spear",
            "schwert": "sword",
            "axt": "axe",
            "spy": "spy",
            "lkav": "light",
            "skav": "heavy",
            "snob": "snob",
            "ram": "ram",
            "kat": "catapult",
        }

        self.building_ids = {
            "haupt": "l_main",
            "kaserne": "l_barracks",
            "schmiede": "l_smith",
            "platz": "l_place",
            "markt": "l_market",
            "holz": "l_wood",
            "lehm": "l_stone",
            "eisen": "l_iron",
            "bauernhof": "l_farm",
            "speicher": "l_storage",
            "versteck": "l_hide",
            "wall": "l_wall",
        }

        self.building_stats = {
            "haupt": 0,
            "kaserne": 0,
            "schmiede": 0,
            "platz": 0,
            "markt": 0,
            "holz": 0,
            "lehm": 0,
            "eisen": 0,
            "bauernhof": 0,
            "speicher": 0,
            "versteck": 0,
            "wall": 0,
        }

    def open_ds(self):
        self.page.goto("https://www.die-staemme.de/")


    def is_login_required(self):
        return self.page.locator("#login_form").count() > 0

    def login_if_needed(self, world):
        # wait briefly to allow page to render login if present
        page = self.page
        username = self.account["username"]
        password = self.account["password"]

        page.wait_for_timeout(1000)

        login_form = page.locator("#login_form")

        if login_form.count() == 0:
            print("Already logged in")
            self.world_select(world)
            return
        print("Login required logging in")

        page.fill("#user", username)
        page.fill("#password", password)
        page.wait_for_timeout(random.uniform(0.3, 0.5))
        login_btn = login_form.locator(".btn-login")
        self.page.screenshot(path="login1.png")
        try:
            if login_btn.count() == 0:
                print("err")
                return
            else:
                login_btn = login_btn.first
                login_btn.click()
                print("pressed the button")
                self.page.screenshot(path="login2.png")
        except Exception as e:
            print(e)
            #page.press("#password", "Enter")
            #page.wait_for_selector("#login_form", state="hidden", timeout=15000)# often more reliable than clicking
            self.world_select(world)
            return

        # wait for successful login (form disappears or URL changes)
        self.page.screenshot(path="login3.png", full_page=True)
        login_btn.wait_for(state="hidden", timeout=15000)
        self.world_select(world)


    def world_select(self, world):
        world_selections = self.page.locator(".world-select")

        if world_selections.count() == 0:
            return
        else:
            if world == "252":
                self.page.goto("https://www.die-staemme.de/page/play/de252")
                #self.page.screenshot(path="debug.png", full_page=True)


    def enter_hauptgeb(self):
        print("enter hauptgeb")

    def coords_zu_dorfid(self, Angriffsdorf, liste):

        ap_string = '{"title":null,"uvMode":0,"world":"de252","twWorld":"de252","items":'
        ap_string += ap_string +"\n"
        for item in liste:
            single_attack = f"https://de252.die-staemme.de/game.php?village={Angriffsdorf}&screen=place&target=19906&spear=2&sword=2&axe=&archer=&spy=&light=&marcher=&heavy=&ram=&catapult=&knight=&snob="


    def get_dorf_stats(self, Dorf):
        time.sleep(1)
        self.ds_bot_prot()
        self.page.goto(f"https://de252.die-staemme.de/game.php?village={Dorf}&screen=overview")
        for name, stat in self.dorf_stats.items():
            try:
                if name in ["holz", "lehm", "eisen"]:
                    value = self.page.locator(f"#{self.ids[name]}").inner_text(timeout=100)
                else:
                    value = self.page.locator(f'strong[data-count="{self.ids[name]}"]').first.inner_text(timeout=100)
                print(value)
                self.dorf_stats[name] = int(value)
            except Exception as e:
                print(e)
        for name, stat in self.building_stats.items():
            try:
                value = self.page.locator(f"#{self.building_ids[name]}").inner_text(timeout=100)
                value = re.search(r"Stufe\s+(\d+)\)", value).group(1)
                print(value)
                self.building_stats[name] = int(value)
            except Exception as e:
                print(e)

        print(self.dorf_stats)
        print(self.building_stats)

    def get_trupp_prod_k(self, Dorf):
        self.page.goto(f"https://de252.die-staemme.de/game.php?village={Dorf}&screen=barracks")
        time.sleep(random.uniform(0.2, 0.15))
        multiple_prods = self.page.locator("tr.sortable_row").count()
        if multiple_prods > 0:
            try:
                last_time = self.page.locator("tr.sortable_row").last.locator("td:nth-child(3)").inner_text(timeout=200)
                print(last_time)
                #turn string into usable timedate
                if "heute" in last_time:
                    value = re.search(r"heute um\s+(\d{2}:\d{2}:\d{2})", last_time).group(1)
                    print(value)
                    return value
            except Exception as e:
                print(e)
        else:
            return "00:00:00"

    def get_trupp_prod_s(self, Dorf):
        self.page.goto(f"https://de252.die-staemme.de/game.php?village={Dorf}&screen=stable")
        time.sleep(random.uniform(0.2, 0.15))
        multiple_prods = self.page.locator("tr.sortable_row").count()
        if multiple_prods > 0:
            try:
                last_time = self.page.locator("tr.sortable_row").last.locator("td:nth-child(3)").inner_text(timeout=200)
                print(last_time)
                #turn string into usable timedate
                if "heute" in last_time:
                    value = re.search(r"heute um\s+(\d{2}:\d{2}:\d{2})", last_time).group(1)
                    print(value)
                    return value
            except Exception as e:
                print(e)
        else:
            return "00:00:00"

    def get_trupp_prod_w(self, Dorf):
        self.page.goto(f"https://de252.die-staemme.de/game.php?village={Dorf}&screen=garage")
        time.sleep(random.uniform(0.2, 0.15))
        multiple_prods = self.page.locator("tr.sortable_row").count()
        if multiple_prods > 0:
            try:
                last_time = self.page.locator("tr.sortable_row").last.locator("td:nth-child(3)").inner_text(timeout=200)
                print(last_time)
                #turn string into usable timedate
                if "heute" in last_time:
                    value = re.search(r"heute um\s+(\d{2}:\d{2}:\d{2})", last_time).group(1)
                    print(value)
                    return value
            except Exception as e:
                print(e)
        else:
            return "00:00:00"

    def prod_trups_d(self, Dorf):
        rem_time = self.get_trupp_prod_k(Dorf)
        if rem_time:
            target_time = datetime.strptime(rem_time, "%H:%M:%S").time()
            target_dt = datetime.combine(datetime.now().date(), target_time)
            remaining = target_dt - datetime.now()
            remaining_mins = int(remaining.total_seconds())/60
            print(target_dt)
            print(remaining)
            print(remaining_mins)
            if remaining_mins < 60:
                time.sleep(random.uniform(0.2, 0.15))
                try:
                    self.prod_d()
                except Exception as e:
                    return

    def prod_d(self):
        print("jetzt 2 truppen spammen")
        self.page.fill("#spear_0", "2")
        time.sleep(random.uniform(0.2, 0.15))
        self.page.fill("#sword_0", "2")
        time.sleep(random.uniform(0.4, 0.15))
        self.page.press("#sword_0", "Enter")  # often more reliable than clicking

    def prod_trups_a(self, Dorf):
        rem_time = self.get_trupp_prod_k(Dorf)
        if rem_time:
            target_time = datetime.strptime(rem_time, "%H:%M:%S").time()
            target_dt = datetime.combine(datetime.now().date(), target_time)
            remaining = target_dt - datetime.now()
            remaining_mins = int(remaining.total_seconds())/60
            print(target_dt)
            print(remaining)
            print(remaining_mins)
            if remaining_mins < 60:
                time.sleep(random.uniform(0.2, 0.15))
                try:
                    self.prod_t_a()
                except Exception as e:
                    return
        self.ds_bot_prot()
        rem_time = self.get_trupp_prod_s(Dorf)
        if rem_time:
            target_time = datetime.strptime(rem_time, "%H:%M:%S").time()
            target_dt = datetime.combine(datetime.now().date(), target_time)
            remaining = target_dt - datetime.now()
            remaining_mins = int(remaining.total_seconds())/60
            print(target_dt)
            print(remaining)
            print(remaining_mins)
            if remaining_mins < 60:
                time.sleep(random.uniform(0.2, 0.15))
                try:
                    self.prod_s_a()
                except Exception as e:
                    return
        self.ds_bot_prot()
        rem_time = self.get_trupp_prod_s(Dorf)
        if rem_time:
            target_time = datetime.strptime(rem_time, "%H:%M:%S").time()
            target_dt = datetime.combine(datetime.now().date(), target_time)
            remaining = target_dt - datetime.now()
            remaining_mins = int(remaining.total_seconds())/60
            print(target_dt)
            print(remaining)
            print(remaining_mins)
            if remaining_mins < 60:
                time.sleep(random.uniform(0.2, 0.15))
                try:
                    self.prod_s_a()
                except Exception as e:
                    return

    def prod_t_a(self):
        print("jetzt 2 truppen spammen")
        self.page.fill("#axe_0", "5")
        time.sleep(random.uniform(0.3, 0.45))
        self.page.press("#axe_0", "Enter")  # often more reliable than clicking

    def prod_s_a(self):
        print("jetzt 2 truppen spammen")
        self.page.fill("#light_0", "3")
        time.sleep(random.uniform(0.3, 0.45))
        self.page.press("#light_0", "Enter")  # often more reliable than clicking


    def farm_runs(self):
        targets = self.target_list
        max_runs = len(self.target_list)
        print(f"{max_runs} farm runs starten")
        for i in range(max_runs):
            try:
                self.ds_bot_prot()
                target = self.target_list[i]
                self.page.goto(target)
                self.page.wait_for_load_state("load")
                time.sleep(random.uniform(0.1, 0.25))
                self.page.locator("#unit_input_sword").wait_for(state="visible", timeout=1000)
                self.page.press("#unit_input_sword", "Enter")  # often more reliable than clicking
                self.page.locator("#troop_confirm_submit").wait_for(state="visible", timeout=1000)
                self.page.locator("#troop_confirm_submit").click(timeout=500)
            except Exception as e:
                continue


    def attack_runs(self, target, attack_time):
        print(f"attack run starten")
        self.ds_bot_prot()
        self.page.goto(target)
        self.page.wait_for_load_state("load")
        self.page.locator("#unit_input_sword").wait_for(state="visible", timeout=1000)
        self.page.press("#unit_input_sword", "Enter")  # often more reliable than clicking
        self.page.locator("#troop_confirm_submit").wait_for(state="visible", timeout=1000)
        while True:
            locator = self.page.locator("#date_arrival")
            locator.wait_for(state="visible", timeout=1000)
            text_value = locator.text_content()
            print(text_value)
            parts = text_value.split("um")
            len(parts)
            print(parts[1])
            curr_attack_time = self.parse_hms(parts[1].strip())

            wait_time = self.wait_until_attack(attack_time,curr_attack_time)

            if wait_time:
                time.sleep(wait_time)
            else:
                break

        self.page.locator("#troop_confirm_submit").wait_for(state="visible", timeout=1000)
        self.page.locator("#troop_confirm_submit").click(timeout=500)


    def farm_god(self):
        self.page.goto(f"https://de252.die-staemme.de/game.php?village={self.account['Dorf'][0]}&screen=am_farm")
        farmgod_link = self.page.locator('a.quickbar_link:has-text("Farmgod")')
        if farmgod_link.count() > 0:
            farmgod_link.click()
            time.sleep(random.uniform(0.2, 0.35))

            farmgod_pop = self.page.locator("#popup_box_FarmGod")
            farmgod_pop.wait_for(state="visible")

            distance = self.page.locator(".optionDistance")
            distance.wait_for(state="visible")
            time.sleep(random.uniform(0.05, 0.1))

            plan_farms_button = farmgod_pop.locator('input[type="button"][value="Plan farms"]')
            plan_farms_button.wait_for(state="visible")
            plan_farms_button.click()

            farm_status = self.page.locator("#FarmGodProgessbar")
            farm_status.wait_for(state="visible")
            farm_text = farm_status.inner_text()
            farm_runs = int(farm_text.split("/")[1].strip())
            farm_status.click()
            time.sleep(random.uniform(0.2, 0.35))
            for action in range(farm_runs):
                self.page.keyboard.press("Enter")
                time.sleep(random.uniform(0.1, 0.16))
                self.ds_bot_prot()
            time.sleep(random.uniform(0.2, 0.35))


    def ds_bot_prot(self):
        row = self.page.locator(".bot-protection-row, .bot.protection.row").first
        if row.count() == 0:
            return False
        try:
            text = row.inner_text(timeout=500)
            print(f"Bot protection detected: {text}")
            bot_link = row.get_by_role("link")
            print(bot_link)
            self.page.screenshot(path="bot_protection1.png")
            self.page.wait_for_timeout(random.uniform(0.3, 0.4))
            bot_link.click()
            bot_link.wait_for(state="hidden", timeout=10000)
            print("searching for hcaptcha window:")
            iframes = self.page.locator("iframe")
            iframes.first.wait_for(timeout=10000)
            self.page.screenshot(path="bot_protection2.png")

            count = iframes.count()
            for i in range(count):
                iframe = iframes.nth(i)
                src = iframe.get_attribute("src")
                print(f"iframe {i}: {src}")
                try:
                    checkbox= self.page.locator("iframe").nth(i).content_frame.get_by_role("checkbox")
                    self.page.wait_for_timeout(random.uniform(0.2,0.4))
                    checkbox.wait_for(state="visible")
                    checkbox.click()
                finally:
                    print("solving captcha now")
            time.sleep(random.uniform(0.4, 0.6))
            return False
        except Exception as e:
            return True


    def parse_hms(self, value: str):
        """Convert 'HH:MM:SS' into a datetime.time object."""
        return datetime.strptime(value.strip(), "%H:%M:%S").time()

    def wait_until_attack(self,target: datetime | str, curr_attack_time: datetime | str):
        """
        Wait efficiently until target time.
        Accepts either a datetime.time or 'HH:MM:SS' string.
        """
        if isinstance(target, str):
            target = datetime.strptime(target, "%H:%M:%S").time()

        now = datetime.now()
        target = datetime.combine(now.date(), target.time())
        if target <= now:
            target += timedelta(days=1)

        if isinstance(curr_attack_time, str):
            target = datetime.strptime(curr_attack_time, "%H:%M:%S").time()

        now = datetime.now()
        curr_attack_time = datetime.combine(now.date(), curr_attack_time)
        if curr_attack_time <= now:
            curr_attack_time += timedelta(days=1)

        remaining = (target - curr_attack_time).total_seconds()

        print(target)
        print(curr_attack_time)
        print(remaining)

        if remaining <= 0:
            return None

        # Sleep in larger chunks when far away, then finer near the target
        if remaining > 60:
            return 30
        elif remaining > 10:
            return 5
        elif remaining > 1:
            return 0.5
        else:
            return 0.01