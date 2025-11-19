# workers/sniper_worker.py
import time
from threading import Event

from PyQt5.QtCore import QThread, pyqtSignal

from selenium_tools.driver import create_driver
from selenium_tools.actions import (
    click_edit_in_dev_wallet,
    click_reply_in_last_group,
    send_telegram_message,
    click_chat_by_name,
    try_sell_100_percent,
)
from selenium_tools.sell_logger import detect_and_log_sell_message
from selenium_tools.wallet_utils import (
    today_wallet_file,
    load_dev_wallets,
    mark_wallet_as_used,
    remove_wallet_from_file,
    today_used_file,
)

class SniperWorker(QThread):
    log = pyqtSignal(str)

    def __init__(self, profile_path, chat_name, amount, parent=None):
        super().__init__(parent)
        self.profile_path = profile_path
        self.chat_name = chat_name
        self.amount = amount
        self._stop = Event()

    def stop(self):
        self._stop.set()

    # -------------------------------------------------------
    # MAIN LOGIC
    # -------------------------------------------------------
    def run(self):
        driver = None
        try:
            self.log.emit("Sniper: starting browser...")
            driver = create_driver(self.profile_path)
            time.sleep(3)

            click_chat_by_name(driver, self.chat_name)
            self.log.emit(f"Sniper: entered chat '{self.chat_name}'")
            time.sleep(2)

            while not self._stop.is_set():

                wallet_file = today_wallet_file()
                wallets = load_dev_wallets(wallet_file)

                if not wallets:
                    self.log.emit("Sniper: không thấy ví trong file, chờ 30s...")
                    for _ in range(30):
                        if self._stop.is_set():
                            break
                        time.sleep(1)
                    continue

                self.log.emit(f"Sniper: processing {len(wallets)} wallets from {wallet_file}")

                for w in wallets:
                    if self._stop.is_set():
                        break

                    self.log.emit(f"Processing wallet: {w}")

                    # 0A - detect SELL MESSAGE (💰 You sold …)
                    if detect_and_log_sell_message(driver):
                        self.log.emit("Lưu thông tin bán → logged")
                        time.sleep(1)

                    # 0B - detect SELL 100% BUTTON
                    if try_sell_100_percent(driver):
                        self.log.emit("Tìm thấy nút 'SELL 100%' → clicked")
                        time.sleep(1.2)

                    # 1 - /sniperpump
                    send_telegram_message(driver, "/sniperpump", clear=False)
                    self.log.emit("=> /sniperpump")
                    time.sleep(1.3)

                    # 2 - edit dev wallet
                    click_edit_in_dev_wallet(driver)
                    self.log.emit("=> Click Edit Dev Wallet")
                    time.sleep(1.2)

                    # 3 - send wallet
                    send_telegram_message(driver, w, clear=True)
                    self.log.emit("=> Sent wallet")
                    time.sleep(1.5)

                    # 4 - choose Snipe X SOL
                    click_reply_in_last_group(driver, "Snipe X SOL")
                    self.log.emit("=> Click Snipe X SOL")
                    time.sleep(1.2)

                    # 5 - send amount
                    send_telegram_message(driver, self.amount, clear=False)
                    self.log.emit(f"=> Sent amount {self.amount}")
                    time.sleep(2)

                    used_file = today_used_file()
                    mark_wallet_as_used(w, used_file)
                    remove_wallet_from_file(w, wallet_file)

                # repeat every 5s to see new wallets
                for _ in range(5):
                    if self._stop.is_set():
                        break
                    time.sleep(1)

        except Exception as e:
            self.log.emit(f"Sniper ERROR: {e}")

        finally:
            if driver:
                driver.quit()
            self.log.emit("Sniper stopped.")
