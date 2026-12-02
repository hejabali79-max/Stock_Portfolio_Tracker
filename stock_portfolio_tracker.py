
import sys
import os
import json
import csv

from datetime import datetime

from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QLabel,
    QPushButton, QVBoxLayout, QHBoxLayout,
    QGridLayout, QFrame, QTableWidget,
    QTableWidgetItem, QComboBox, QSpinBox,
    QMessageBox, QFileDialog, QHeaderView,
    QAbstractItemView, QLineEdit
)

from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont


# ==========================================================
# STOCK PORTFOLIO TRACKER - CODEALPHA INTERNSHIP TASK 2
# PYQT5 DESKTOP APPLICATION
# ==========================================================


class StockPortfolioApp(QMainWindow):

    def __init__(self):
        super().__init__()

        self.setWindowTitle("Stock Portfolio Tracker")
        self.setMinimumSize(1050, 700)
        self.resize(1250, 780)

        # Sample stock prices (not live market data)
        self.stock_prices = {
            "AAPL": 230.00,
            "GOOGL": 175.00,
            "MSFT": 420.00,
            "TSLA": 250.00,
            "AMZN": 190.00,
            "META": 600.00,
            "NVDA": 140.00,
            "NFLX": 850.00,
            "ORCL": 180.00,
            "INTC": 25.00
        }

        self.portfolio = {}

        self.data_file = "portfolio_data.json"

        self.load_portfolio()

        self.setup_ui()
        self.apply_theme()
        self.refresh_dashboard()

    # ======================================================
    # LOAD PORTFOLIO
    # ======================================================

    def load_portfolio(self):

        if os.path.exists(self.data_file):

            try:
                with open(
                    self.data_file, "r", encoding="utf-8"
                ) as file:

                    saved_data = json.load(file)

                for stock, quantity in saved_data.items():

                    if (
                        stock in self.stock_prices
                        and isinstance(quantity, int)
                        and not isinstance(quantity, bool)
                        and quantity > 0
                    ):
                        self.portfolio[stock] = quantity

            except (OSError, ValueError, TypeError):
                self.portfolio = {}

    # ======================================================
    # SAVE PORTFOLIO
    # ======================================================

    def save_portfolio(self):

        try:

            with open(
                self.data_file, "w", encoding="utf-8"
            ) as file:

                json.dump(self.portfolio, file, indent=4)

            return True

        except OSError as error:

            QMessageBox.warning(
                self,
                "Save Error",
                f"Could not save portfolio:\n{error}"
            )

            return False

    # ======================================================
    # MAIN USER INTERFACE
    # ======================================================

    def setup_ui(self):

        central = QWidget()
        self.setCentralWidget(central)

        main_layout = QVBoxLayout(central)
        main_layout.setContentsMargins(28, 22, 28, 22)
        main_layout.setSpacing(18)

        # HEADER
        header = QHBoxLayout()

        title_layout = QVBoxLayout()

        title = QLabel("STOCK PORTFOLIO")
        title.setObjectName("mainTitle")

        subtitle = QLabel(
            "Investment management dashboard"
        )
        subtitle.setObjectName("subtitle")

        title_layout.addWidget(title)
        title_layout.addWidget(subtitle)

        header.addLayout(title_layout)
        header.addStretch()

        self.date_label = QLabel(
            datetime.now().strftime("%d %B %Y")
        )
        self.date_label.setObjectName("dateLabel")

        header.addWidget(self.date_label)

        main_layout.addLayout(header)

        # DASHBOARD CARDS
        cards_layout = QGridLayout()
        cards_layout.setSpacing(15)

        self.total_card = self.create_card(
            "TOTAL INVESTMENT",
            "$0.00",
            "totalValue"
        )

        self.stock_card = self.create_card(
            "STOCK TYPES",
            "0",
            "stockValue"
        )

        self.shares_card = self.create_card(
            "TOTAL SHARES",
            "0",
            "sharesValue"
        )

        cards_layout.addWidget(self.total_card, 0, 0)
        cards_layout.addWidget(self.stock_card, 0, 1)
        cards_layout.addWidget(self.shares_card, 0, 2)

        main_layout.addLayout(cards_layout)

        # PORTFOLIO SECTION
        section_header = QHBoxLayout()

        section_title = QLabel("MY PORTFOLIO")
        section_title.setObjectName("sectionTitle")

        section_header.addWidget(section_title)
        section_header.addStretch()

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText(
            "Search stock..."
        )
        self.search_input.setMaximumWidth(220)
        self.search_input.textChanged.connect(
            self.search_stock
        )

        section_header.addWidget(self.search_input)

        main_layout.addLayout(section_header)

        # PORTFOLIO TABLE
        self.table = QTableWidget()

        self.table.setColumnCount(5)

        self.table.setHorizontalHeaderLabels([
            "STOCK SYMBOL",
            "QUANTITY",
            "PRICE ($)",
            "INVESTMENT ($)",
            "ALLOCATION (%)"
        ])

        self.table.horizontalHeader().setSectionResizeMode(
            QHeaderView.Stretch
        )

        self.table.setSelectionBehavior(
            QAbstractItemView.SelectRows
        )

        self.table.setSelectionMode(
            QAbstractItemView.SingleSelection
        )

        self.table.setEditTriggers(
            QAbstractItemView.NoEditTriggers
        )

        self.table.verticalHeader().setVisible(False)
        self.table.setAlternatingRowColors(True)

        main_layout.addWidget(self.table, 1)

        # ADD STOCK SECTION
        add_frame = QFrame()
        add_frame.setObjectName("inputFrame")

        add_layout = QVBoxLayout(add_frame)

        add_title = QLabel("MANAGE YOUR INVESTMENTS")
        add_title.setObjectName("sectionTitle")

        add_layout.addWidget(add_title)

        controls = QHBoxLayout()

        self.stock_combo = QComboBox()
        self.stock_combo.setEditable(True)
        self.stock_combo.addItems(
            sorted(self.stock_prices.keys())
        )
        self.stock_combo.setCurrentIndex(-1)
        self.stock_combo.lineEdit().setPlaceholderText(
            "Select stock symbol"
        )

        self.quantity_input = QSpinBox()
        self.quantity_input.setRange(1, 1000000)
        self.quantity_input.setValue(1)
        self.quantity_input.setPrefix("Shares: ")

        controls.addWidget(self.stock_combo, 2)
        controls.addWidget(self.quantity_input, 1)

        add_button = QPushButton("+ ADD STOCK")
        add_button.setObjectName("primaryButton")
        add_button.clicked.connect(self.add_stock)

        update_button = QPushButton("UPDATE")
        update_button.clicked.connect(self.update_stock)

        remove_button = QPushButton("REMOVE")
        remove_button.setObjectName("dangerButton")
        remove_button.clicked.connect(self.remove_stock)

        controls.addWidget(add_button)
        controls.addWidget(update_button)
        controls.addWidget(remove_button)

        add_layout.addLayout(controls)

        main_layout.addWidget(add_frame)

        # EXPORT BUTTONS
        export_layout = QHBoxLayout()

        self.status_label = QLabel(
            "Ready | Sample prices are used"
        )
        self.status_label.setObjectName("statusLabel")

        export_layout.addWidget(self.status_label)
        export_layout.addStretch()

        txt_button = QPushButton("EXPORT TXT")
        txt_button.clicked.connect(self.export_txt)

        csv_button = QPushButton("EXPORT CSV")
        csv_button.clicked.connect(self.export_csv)

        refresh_button = QPushButton("REFRESH")
        refresh_button.clicked.connect(
            self.refresh_dashboard
        )

        export_layout.addWidget(refresh_button)
        export_layout.addWidget(txt_button)
        export_layout.addWidget(csv_button)

        main_layout.addLayout(export_layout)

    # ======================================================
    # DASHBOARD CARDS
    # ======================================================

    def create_card(self, heading, value, value_name):

        card = QFrame()
        card.setObjectName("dashboardCard")

        layout = QVBoxLayout(card)
        layout.setContentsMargins(20, 18, 20, 18)

        heading_label = QLabel(heading)
        heading_label.setObjectName("cardHeading")

        value_label = QLabel(value)
        value_label.setObjectName(value_name)

        layout.addWidget(heading_label)
        layout.addWidget(value_label)

        if value_name == "totalValue":
            self.total_value_label = value_label

        elif value_name == "stockValue":
            self.stock_value_label = value_label

        elif value_name == "sharesValue":
            self.shares_value_label = value_label

        return card

    # ======================================================
    # ADD STOCK
    # ======================================================

    def add_stock(self):

        stock = self.stock_combo.currentText().upper().strip()

        if stock not in self.stock_prices:

            QMessageBox.warning(
                self,
                "Invalid Stock",
                "Please select a stock from the available list."
            )
            return

        quantity = self.quantity_input.value()

        self.portfolio[stock] = (
            self.portfolio.get(stock, 0) + quantity
        )

        self.save_portfolio()
        self.refresh_dashboard()

        self.status_label.setText(
            f"Successfully added {quantity} shares of {stock}."
        )

        self.stock_combo.setCurrentIndex(-1)
        self.quantity_input.setValue(1)

    # ======================================================
    # UPDATE STOCK
    # ======================================================

    def update_stock(self):

        stock = self.get_selected_stock()

        if not stock:
            return

        quantity = self.quantity_input.value()

        self.portfolio[stock] = quantity

        self.save_portfolio()
        self.refresh_dashboard()

        self.status_label.setText(
            f"{stock} quantity updated to {quantity}."
        )

    # ======================================================
    # REMOVE STOCK
    # ======================================================

    def remove_stock(self):

        stock = self.get_selected_stock()

        if not stock:
            return

        answer = QMessageBox.question(
            self,
            "Confirm Removal",
            f"Remove {stock} from your portfolio?",
            QMessageBox.Yes | QMessageBox.No
        )

        if answer == QMessageBox.Yes:

            del self.portfolio[stock]

            self.save_portfolio()
            self.refresh_dashboard()

            self.status_label.setText(
                f"{stock} removed successfully."
            )

    # ======================================================
    # GET SELECTED STOCK
    # ======================================================

    def get_selected_stock(self):

        selected = self.table.selectedItems()

        if not selected:

            QMessageBox.warning(
                self,
                "No Selection",
                "Please select a stock row from the portfolio table."
            )

            return None

        stock = self.table.item(
            selected[0].row(), 0
        ).text()

        self.stock_combo.setCurrentText(stock)

        self.quantity_input.setValue(
            self.portfolio[stock]
        )

        return stock

    # ======================================================
    # CALCULATE TOTAL INVESTMENT
    # ======================================================

    def calculate_total(self):

        total = 0

        for stock, quantity in self.portfolio.items():

            total += self.stock_prices[stock] * quantity

        return total

    # ======================================================
    # REFRESH DASHBOARD
    # ======================================================

    def refresh_dashboard(self):

        self.table.setRowCount(0)

        total = self.calculate_total()

        total_shares = sum(self.portfolio.values())

        for stock, quantity in sorted(
            self.portfolio.items()
        ):

            price = self.stock_prices[stock]

            investment = price * quantity

            allocation = (
                (investment / total) * 100
                if total > 0 else 0
            )

            row = self.table.rowCount()

            self.table.insertRow(row)

            values = [
                stock,
                str(quantity),
                f"{price:,.2f}",
                f"{investment:,.2f}",
                f"{allocation:.2f}%"
            ]

            for column, value in enumerate(values):

                item = QTableWidgetItem(value)

                item.setTextAlignment(
                    Qt.AlignCenter
                )

                if column == 0:
                    item.setForeground(
                        Qt.cyan
                    )

                self.table.setItem(
                    row, column, item
                )

        self.total_value_label.setText(
            f"${total:,.2f}"
        )

        self.stock_value_label.setText(
            str(len(self.portfolio))
        )

        self.shares_value_label.setText(
            f"{total_shares:,}"
        )

        self.date_label.setText(
            datetime.now().strftime("%d %B %Y")
        )

    # ======================================================
    # SEARCH STOCK
    # ======================================================

    def search_stock(self, text):

        text = text.strip().upper()

        for row in range(self.table.rowCount()):

            item = self.table.item(row, 0)

            if item:

                match = text in item.text().upper()

                self.table.setRowHidden(
                    row, not match
                )

    # ======================================================
    # EXPORT TXT
    # ======================================================

    def export_txt(self):

        if not self.portfolio:

            QMessageBox.information(
                self,
                "Empty Portfolio",
                "Add some stocks before exporting."
            )
            return

        filename, _ = QFileDialog.getSaveFileName(
            self,
            "Export Portfolio as TXT",
            "portfolio_report.txt",
            "Text Files (*.txt)"
        )

        if not filename:
            return

        try:

            with open(
                filename, "w", encoding="utf-8"
            ) as file:

                file.write(
                    "STOCK PORTFOLIO REPORT\n"
                )

                file.write("=" * 65 + "\n")

                file.write(
                    "Generated: "
                    + datetime.now().strftime(
                        "%Y-%m-%d %H:%M:%S"
                    )
                    + "\n\n"
                )

                file.write(
                    f"{'STOCK':<12}"
                    f"{'QUANTITY':<12}"
                    f"{'PRICE':<15}"
                    f"{'INVESTMENT':<15}\n"
                )

                file.write("-" * 65 + "\n")

                for stock, quantity in sorted(
                    self.portfolio.items()
                ):

                    price = self.stock_prices[stock]

                    investment = price * quantity

                    file.write(
                        f"{stock:<12}"
                        f"{quantity:<12}"
                        f"{price:<15.2f}"
                        f"{investment:<15.2f}\n"
                    )

                file.write("-" * 65 + "\n")

                file.write(
                    f"\nTOTAL INVESTMENT: "
                    f"${self.calculate_total():,.2f}\n"
                )

            QMessageBox.information(
                self,
                "Export Successful",
                f"TXT report saved successfully:\n{filename}"
            )

        except OSError as error:

            QMessageBox.critical(
                self,
                "Export Error",
                str(error)
            )

    # ======================================================
    # EXPORT CSV
    # ======================================================

    def export_csv(self):

        if not self.portfolio:

            QMessageBox.information(
                self,
                "Empty Portfolio",
                "Add some stocks before exporting."
            )
            return

        filename, _ = QFileDialog.getSaveFileName(
            self,
            "Export Portfolio as CSV",
            "portfolio_report.csv",
            "CSV Files (*.csv)"
        )

        if not filename:
            return

        try:

            with open(
                filename,
                "w",
                newline="",
                encoding="utf-8"
            ) as file:

                writer = csv.writer(file)

                writer.writerow([
                    "Stock",
                    "Quantity",
                    "Price",
                    "Investment Value",
                    "Allocation (%)"
                ])

                total = self.calculate_total()

                for stock, quantity in sorted(
                    self.portfolio.items()
                ):

                    price = self.stock_prices[stock]

                    investment = price * quantity

                    allocation = (
                        investment / total * 100
                        if total > 0 else 0
                    )

                    writer.writerow([
                        stock,
                        quantity,
                        price,
                        investment,
                        round(allocation, 2)
                    ])

                writer.writerow([])

                writer.writerow([
                    "TOTAL INVESTMENT",
                    "",
                    "",
                    total,
                    ""
                ])

            QMessageBox.information(
                self,
                "Export Successful",
                f"CSV report saved successfully:\n{filename}"
            )

        except OSError as error:

            QMessageBox.critical(
                self,
                "Export Error",
                str(error)
            )

    # ======================================================
    # DARK GOLD PREMIUM THEME
    # ======================================================

    def apply_theme(self):

        self.setStyleSheet("""

            QMainWindow {
                background-color: #101116;
            }

            QWidget {
                color: #E9E9EC;
                font-family: 'Segoe UI';
                font-size: 13px;
            }

            QLabel#mainTitle {
                color: #D6B36A;
                font-size: 29px;
                font-weight: bold;
            }

            QLabel#subtitle {
                color: #858792;
                font-size: 13px;
            }

            QLabel#dateLabel {
                color: #D6B36A;
                background-color: #22232B;
                padding: 12px 18px;
                border-radius: 9px;
                font-weight: bold;
            }

            QLabel#sectionTitle {
                color: #D6B36A;
                font-size: 17px;
                font-weight: bold;
                letter-spacing: 1px;
            }

            QFrame#dashboardCard {
                background-color: #1C1D25;
                border: 1px solid #34343D;
                border-radius: 13px;
            }

            QLabel#cardHeading {
                color: #92939F;
                font-size: 11px;
                font-weight: bold;
            }

            QLabel#totalValue {
                color: #D6B36A;
                font-size: 27px;
                font-weight: bold;
            }

            QLabel#stockValue,
            QLabel#sharesValue {
                color: #F1F1F3;
                font-size: 27px;
                font-weight: bold;
            }

            QFrame#inputFrame {
                background-color: #1C1D25;
                border: 1px solid #34343D;
                border-radius: 13px;
            }

            QLineEdit, QComboBox, QSpinBox {
                background-color: #292A33;
                border: 1px solid #41424C;
                border-radius: 7px;
                padding: 11px;
                color: white;
                min-height: 22px;
            }

            QLineEdit:focus,
            QComboBox:focus,
            QSpinBox:focus {
                border: 1px solid #D6B36A;
            }

            QComboBox QAbstractItemView {
                background-color: #292A33;
                color: white;
                selection-background-color: #68542F;
            }

            QPushButton {
                background-color: #30313B;
                color: #E9E9EC;
                border: 1px solid #454651;
                border-radius: 7px;
                padding: 11px 17px;
                font-weight: bold;
            }

            QPushButton:hover {
                background-color: #41424D;
                border: 1px solid #D6B36A;
            }

            QPushButton#primaryButton {
                background-color: #B89551;
                color: #141414;
                border: none;
            }

            QPushButton#primaryButton:hover {
                background-color: #D6B36A;
            }

            QPushButton#dangerButton {
                background-color: #762D36;
                color: white;
                border: none;
            }

            QPushButton#dangerButton:hover {
                background-color: #963B47;
            }

            QTableWidget {
                background-color: #1C1D25;
                alternate-background-color: #22232C;
                border: 1px solid #34343D;
                border-radius: 10px;
                gridline-color: #30313A;
                selection-background-color: #51432B;
                selection-color: white;
            }

            QHeaderView::section {
                background-color: #292A33;
                color: #D6B36A;
                padding: 13px;
                border: none;
                font-weight: bold;
            }

            QTableWidget::item {
                padding: 8px;
            }

            QLabel#statusLabel {
                color: #92939F;
                font-size: 11px;
            }

            QScrollBar:vertical {
                background: #1C1D25;
                width: 9px;
            }

            QScrollBar::handle:vertical {
                background: #555662;
                border-radius: 4px;
            }

        """)

    # ======================================================
    # CLOSE EVENT
    # ======================================================

    def closeEvent(self, event):

        self.save_portfolio()

        event.accept()


# ==========================================================
# RUN APPLICATION
# ==========================================================

if __name__ == "__main__":

    app = QApplication(sys.argv)

    app.setStyle("Fusion")

    window = StockPortfolioApp()
    window.show()

    sys.exit(app.exec_())
