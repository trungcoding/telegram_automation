# selenium_tools/wallet_utils.py

import os
from datetime import datetime
from selenium.webdriver.common.by import By

# ============================
# FILE NAME THEO NGÀY
# ============================
def today_wallet_file():
    """File chứa ví cần xử lý (dev wallet trong ngày)."""
    return f"dev_wallets_{datetime.now().strftime('%Y%m%d')}.txt"


def today_used_file():
    """File chứa ví đã dùng trong ngày (format giống dev_wallet)."""
    return f"used_wallets_{datetime.now().strftime('%Y%m%d')}.txt"


# ============================
# LOAD WALLET LIST
# ============================
def load_dev_wallets(filename=None):
    if filename is None:
        filename = today_wallet_file()

    if not os.path.exists(filename):
        return []

    with open(filename, "r", encoding="utf-8") as f:
        return [line.strip() for line in f if len(line.strip()) >= 30]


def load_used_wallets(filename=None):
    if filename is None:
        filename = today_used_file()

    if not os.path.exists(filename):
        return set()

    with open(filename, "r", encoding="utf-8") as f:
        return {line.strip() for line in f if len(line.strip()) >= 30}


# ============================
# SAVE NEW WALLETS
# ============================
def get_and_save_dev_wallet(driver, filename=None):
    if filename is None:
        filename = today_wallet_file()

    used = load_used_wallets()
    existing = set(load_dev_wallets(filename))

    elements = driver.find_elements(By.CSS_SELECTOR, "code.monospace-text")
    new_wallets = {e.text.strip() for e in elements if len(e.text.strip()) >= 30}

    final = sorted((existing | new_wallets) - used)

    with open(filename, "w", encoding="utf-8") as f:
        for w in final:
            f.write(w + "\n")

    return final


# ============================
# MARK WALLET AS USED
# ============================
def mark_wallet_as_used(wallet, used_file=None):
    if used_file is None:
        used_file = today_used_file()

    with open(used_file, "a", encoding="utf-8") as f:
        f.write(wallet + "\n")


def remove_wallet_from_file(wallet, filename=None):
    if filename is None:
        filename = today_wallet_file()

    if not os.path.exists(filename):
        return

    with open(filename, "r", encoding="utf-8") as f:
        lines = [l.strip() for l in f if l.strip()]

    with open(filename, "w", encoding="utf-8") as f:
        for l in lines:
            if l != wallet:
                f.write(l + "\n")
