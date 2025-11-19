# workers/collector_worker.py
import time
from threading import Event
from PyQt5.QtCore import QThread, pyqtSignal

import os
from selenium_tools.wallet_utils import today_wallet_file, today_used_file, get_and_save_dev_wallet
from selenium_tools.driver import create_driver
from selenium_tools.actions import click_chat_by_name


class CollectorWorker(QThread):
    log = pyqtSignal(str)
    walletCount = pyqtSignal(int)

    def __init__(self, profile_path, chat_name, interval_sec=30):
        super().__init__()
        self.profile_path = profile_path
        self.chat_name = chat_name
        self.interval_sec = interval_sec
        self._stop = Event()

    def stop(self):
        self._stop.set()

    def run(self):
        driver = None
        try:
            self.log.emit("Collector: starting browser...")
            driver = create_driver(self.profile_path)
            time.sleep(3)

            click_chat_by_name(driver, self.chat_name)
            self.log.emit(f"Collector: opened chat {self.chat_name}")

            while not self._stop.is_set():
                wallet_file = today_wallet_file()

                wallets = get_and_save_dev_wallet(driver, wallet_file)
                self.walletCount.emit(len(wallets))
                self.log.emit(f"Collector: updated {len(wallets)} wallets → {wallet_file}")

                for _ in range(self.interval_sec):
                    if self._stop.is_set():
                        break
                    time.sleep(1)

        except Exception as e:
            self.log.emit(f"Collector ERROR: {e}")

        finally:
            if driver:
                driver.quit()
            self.log.emit("Collector stopped.")
