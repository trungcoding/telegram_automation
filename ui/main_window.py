# ui/main_window.py
from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QGroupBox, QFormLayout,
    QLineEdit, QSpinBox, QLabel, QPushButton, QTextEdit, QHBoxLayout
)

from workers.collector_worker import CollectorWorker
from workers.sniper_worker import SniperWorker
from ui.theme import apply_dark_theme


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.collector = None
        self.sniper = None

        self.setWindowTitle("MevX Bot Controller")
        self.setMinimumSize(600, 500)

        self._init_ui()
        apply_dark_theme(self)

    def _init_ui(self):
        central = QWidget()
        layout = QVBoxLayout(central)

        # ===========================================================
        # COLLECTOR SECTION
        # ===========================================================
        grp = QGroupBox("Collector")
        form = QFormLayout(grp)

        self.ed_col_profile = QLineEdit(r"C:\ChromeProfiles\TelegramA")
        self.ed_col_chat = QLineEdit("Data")
        self.ed_col_interval = QSpinBox()
        self.ed_col_interval.setRange(5, 3600)
        self.ed_col_interval.setValue(30)

        form.addRow("Chrome profile:", self.ed_col_profile)
        form.addRow("Chat:", self.ed_col_chat)
        form.addRow("Interval (s):", self.ed_col_interval)

        h = QHBoxLayout()
        self.btn_col_start = QPushButton("Start Collector")
        self.btn_col_stop = QPushButton("Stop")
        self.btn_col_stop.setEnabled(False)

        h.addWidget(self.btn_col_start)
        h.addWidget(self.btn_col_stop)
        form.addRow(h)

        self.lb_wallet_count = QLabel("Wallets: 0")
        form.addRow("Status:", self.lb_wallet_count)

        layout.addWidget(grp)

        # ===========================================================
        # SNIPER SECTION
        # ===========================================================
        grp2 = QGroupBox("Sniper")
        form2 = QFormLayout(grp2)

        self.ed_sni_profile = QLineEdit(r"C:\ChromeProfiles\TelegramB")
        self.ed_sni_chat = QLineEdit("MevX Bot")
        self.ed_sni_amount = QLineEdit("0.001")

        form2.addRow("Chrome profile:", self.ed_sni_profile)
        form2.addRow("Chat:", self.ed_sni_chat)
        form2.addRow("Amount (SOL):", self.ed_sni_amount)

        h2 = QHBoxLayout()
        self.btn_sni_start = QPushButton("Start Sniper")
        self.btn_sni_stop = QPushButton("Stop")
        self.btn_sni_stop.setEnabled(False)

        h2.addWidget(self.btn_sni_start)
        h2.addWidget(self.btn_sni_stop)
        form2.addRow(h2)

        layout.addWidget(grp2)

        # ===========================================================
        # CREATE EXCEL BUTTON
        # ===========================================================
        self.btn_create_excel = QPushButton("Create Excel (Sell Logs)")
        layout.addWidget(self.btn_create_excel)
        self.btn_create_excel.clicked.connect(self.export_excel)

        # ===========================================================
        # LOG VIEW
        # ===========================================================
        self.log_edit = QTextEdit()
        self.log_edit.setReadOnly(True)
        layout.addWidget(self.log_edit)

        # connect actions
        self.btn_col_start.clicked.connect(self.start_collector)
        self.btn_col_stop.clicked.connect(self.stop_collector)
        self.btn_sni_start.clicked.connect(self.start_sniper)
        self.btn_sni_stop.clicked.connect(self.stop_sniper)

        self.setCentralWidget(central)

    # ===============================================================
    # COLLECTOR
    # ===============================================================
    def start_collector(self):
        if self.collector:
            return

        self.collector = CollectorWorker(
            profile_path=self.ed_col_profile.text(),
            chat_name=self.ed_col_chat.text(),
            interval_sec=self.ed_col_interval.value(),
        )
        self.collector.log.connect(self.append_log)
        self.collector.walletCount.connect(
            lambda n: self.lb_wallet_count.setText(f"Wallets: {n}")
        )
        self.collector.finished.connect(self._collector_finished)
        self.collector.start()

        self.btn_col_start.setEnabled(False)
        self.btn_col_stop.setEnabled(True)
        self.append_log("Collector started")

    def stop_collector(self):
        if self.collector:
            self.collector.stop()

    def _collector_finished(self):
        self.collector = None
        self.btn_col_start.setEnabled(True)
        self.btn_col_stop.setEnabled(False)
        self.append_log("Collector stopped")

    # ===============================================================
    # SNIPER
    # ===============================================================
    def start_sniper(self):
        if self.sniper:
            return

        self.sniper = SniperWorker(
            profile_path=self.ed_sni_profile.text(),
            chat_name=self.ed_sni_chat.text(),
            amount=self.ed_sni_amount.text(),
        )
        self.sniper.log.connect(self.append_log)
        self.sniper.finished.connect(self._sniper_finished)
        self.sniper.start()

        self.btn_sni_start.setEnabled(False)
        self.btn_sni_stop.setEnabled(True)
        self.append_log("Sniper started")

    def stop_sniper(self):
        if self.sniper:
            self.sniper.stop()

    def _sniper_finished(self):
        self.sniper = None
        self.btn_sni_start.setEnabled(True)
        self.btn_sni_stop.setEnabled(False)
        self.append_log("Sniper stopped")

    # ===============================================================
    # EXPORT EXCEL
    # ===============================================================
    def export_excel(self):
        try:
            from selenium_tools.sell_logger import (
                monthly_sell_log_file,
                convert_monthly_log_to_excel
            )
            import os

            log_txt = monthly_sell_log_file()
            if not os.path.exists(log_txt):
                self.append_log("❌ No monthly sell log file found.")
                return

            excel_path = log_txt.replace(".txt", ".xlsx")
            convert_monthly_log_to_excel(log_txt, excel_path)
            self.append_log(f"✅ Excel exported: {excel_path}")

        except Exception as e:
            self.append_log(f"❌ Error exporting Excel: {e}")

    # ===============================================================
    # LOG
    # ===============================================================
    def append_log(self, text: str):
        self.log_edit.append(text)
