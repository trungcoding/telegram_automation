# selenium_tools/actions.py
import time
import os
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


def click_chat_by_name(driver, name, timeout=15):
    xpath = (
        f"//a[contains(@class,'chatlist-chat')]"
        f"//*[contains(@class,'peer-title')][contains(., '{name}')]/ancestor::a"
    )
    chat = WebDriverWait(driver, timeout).until(
        EC.presence_of_element_located((By.XPATH, xpath))
    )
    driver.execute_script("arguments[0].scrollIntoView({block:'center'});", chat)
    time.sleep(0.2)

    try:
        chat.click()
    except Exception:
        driver.execute_script("""
            var e = arguments[0];
            e.dispatchEvent(new MouseEvent('mousedown',{bubbles:true}));
            e.dispatchEvent(new MouseEvent('mouseup',{bubbles:true}));
            e.dispatchEvent(new MouseEvent('click',{bubbles:true}));
        """, chat)


def send_telegram_message(driver, text, clear=True):
    box = driver.find_element(
        By.CSS_SELECTOR,
        "div.input-message-input[contenteditable='true']:not(.input-field-input-fake)"
    )

    driver.execute_script("arguments[0].focus();", box)
    time.sleep(0.1)

    if clear:
        box.send_keys(Keys.CONTROL, 'a')
        box.send_keys(Keys.DELETE)
        time.sleep(0.1)

    box.send_keys(text)
    box.send_keys(Keys.ENTER)
    time.sleep(0.15)


def click_edit_in_dev_wallet(driver, timeout=10):
    row_xpath = "//div[contains(@class,'reply-markup-row')][.//span[contains(., 'Dev Wallet Address')]]"

    rows = WebDriverWait(driver, timeout).until(
        lambda d: d.find_elements(By.XPATH, row_xpath)
    )
    row = rows[-1]
    btns = row.find_elements(By.TAG_NAME, "button")

    if len(btns) < 2:
        raise Exception("Không tìm thấy nút Edit dev wallet.")

    btn = btns[1]
    driver.execute_script("arguments[0].click();", btn)
    time.sleep(0.2)


def click_reply_in_last_group(driver, text, timeout=8):
    group = WebDriverWait(driver, timeout).until(
        EC.presence_of_element_located(
            (By.CSS_SELECTOR, "div.bubbles-group.bubbles-group-last")
        )
    )
    xpath = f".//button[contains(@class,'reply-markup-button')][contains(.,'{text}')]"
    btn = group.find_element(By.XPATH, xpath)
    driver.execute_script("arguments[0].click();", btn)
    time.sleep(0.2)


def try_sell_100_percent(driver, timeout=2):
    try:
        group = driver.find_elements(By.CSS_SELECTOR, "div.bubbles-group.bubbles-group-last")
        if not group:
            return False

        group = group[-1]  # nhóm cuối cùng

        btn = group.find_elements(
            By.XPATH,
            ".//button[contains(@class,'reply-markup-button')][.//span[contains(., 'Sell 100%')]]"
        )

        if not btn:
            return False

        btn = btn[0]
        driver.execute_script("arguments[0].scrollIntoView({block:'center'});", btn)
        time.sleep(0.25)
        driver.execute_script("arguments[0].click();", btn)
        time.sleep(0.5)

        return True

    except Exception:
        return False
