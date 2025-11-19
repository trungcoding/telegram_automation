def apply_dark_theme(win):
    win.setStyleSheet("""
    QMainWindow {
        background-color: #231b2e;
    }
    QWidget {
        color: #f4eaff;
        background-color: #231b2e;
        font-size: 11pt;
    }
    QGroupBox {
        border: 1px solid #bda5ff;
        border-radius: 8px;
        margin-top: 14px;
        color: #e8d9ff;
        font-weight: bold;
        padding: 6px;
    }
    QGroupBox::title {
        subcontrol-origin: margin;
        subcontrol-position: top left;
        padding: 0 8px;
    }
    QLineEdit, QSpinBox, QTextEdit {
        background-color: #2f2642;
        border: 1px solid #c7b2ff;
        border-radius: 6px;
        padding: 6px 8px;
        selection-background-color: #c59bff;
        selection-color: white;
    }
    QPushButton {
        background-color: #8a63d2;
        border-radius: 6px;
        padding: 7px 14px;
        font-weight: bold;
        color: #f4eaff;
    }
    QPushButton:hover {
        background-color: #a47bff;
    }
    QPushButton:pressed {
        background-color: #764ec1;
    }
    QPushButton:disabled {
        background-color: #4a3f66;
        color: #a899c9;
    }
    QTextEdit {
        background-color: #2e2441;
        border: 1px solid #bda5ff;
        border-radius: 6px;
        padding: 6px;
    }
    """)