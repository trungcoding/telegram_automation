# selenium_tools/sell_logger.py

import os
import re
import pandas as pd
from bs4 import BeautifulSoup
from datetime import datetime
from selenium.webdriver.common.by import By


# ==============================
# 1) Lấy file log theo THÁNG
# ==============================
def monthly_sell_log_file():
    now = datetime.now()
    return f"sell_logs_{now.strftime('%Y_%m')}.txt"


# ==============================
# 2) Detect SELL và lưu vào file
# ==============================
def detect_and_log_sell_message(driver, base_dir="."):
    """
    Kiểm tra message SELL và lưu log theo tháng.
    """
    try:
        groups = driver.find_elements(By.CSS_SELECTOR, "div.bubbles-group.bubbles-group-last")
        if not groups:
            return False

        html = groups[-1].get_attribute("innerHTML")
        soup = BeautifulSoup(html, "html.parser")

        msg = soup.find("span", class_="translatable-message")
        if not msg:
            return False

        raw = msg.get_text(" ", strip=True)
        if "You sold" not in raw:
            return False

        time_span = soup.find("span", class_="time-inner")
        timestamp = (
            time_span.get("title")
            if time_span
            else datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        )

        log_file = os.path.join(base_dir, monthly_sell_log_file())

        with open(log_file, "a", encoding="utf-8") as f:
            f.write(f"{timestamp} | {raw}\n")

        return True

    except Exception:
        return False


# ==============================
# 3) TXT → Excel
# ==============================
def convert_monthly_log_to_excel(log_txt_path, output_excel_path):
    """
    Đọc file log theo tháng -> xuất ra Excel
    Columns: time, raw_message, token, amount, sol_value, wallet
    """

    rows = []
    pattern = r"You sold ([\d\.Kk]+)\s+([A-Za-z0-9_]+).*?([\d\.]+)\s*SOL.*?Wallet:\s*([A-Za-z0-9]+)"

    with open(log_txt_path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if "You sold" not in line:
                continue

            timestamp, raw = line.split("|", 1)
            timestamp = timestamp.strip()
            raw = raw.strip()

            m = re.search(pattern, raw)
            if m:
                amount_str = m.group(1)
                token = m.group(2)
                sol_value = m.group(3)
                wallet = m.group(4)
            else:
                amount_str = token = sol_value = wallet = ""

            rows.append({
                "time": timestamp,
                "raw_message": raw,
                "amount": amount_str,
                "token": token,
                "sol_value": sol_value,
                "wallet": wallet
            })

    df = pd.DataFrame(rows)
    df.to_excel(output_excel_path, index=False)
