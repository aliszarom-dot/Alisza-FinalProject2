from PyQt6.QtWidgets import *
from PyQt6.QtGui import QIntValidator
from PyQt6.QtCore import QTimer
from gui import *
import csv
import os

CSV_FILE = 'votes.csv'

class Logic(QMainWindow, Ui_VotingWindow):
    def __init__(self):
        super().__init__()
        self.setupUi(self)

        # Groups voter affiliation and candidate radio buttons so they are independent
        for btn in [self.Democrat, self.Republican, self.Jessie, self.James, self.Ruben]:
            btn.setAutoExclusive(False)

        self.party_group = QButtonGroup(self)
        self.party_group.addButton(self.Democrat)
        self.party_group.addButton(self.Republican)

        self.candidate_group = QButtonGroup(self)
        self.candidate_group.addButton(self.Jessie)
        self.candidate_group.addButton(self.James)
        self.candidate_group.addButton(self.Ruben)

        # Creates csv file and headers
        with open(CSV_FILE, 'w', newline='') as file:
            writer = csv.writer(file)
            writer.writerow(['Voter ID', 'Party Affiliation', 'Candidate'])

        # Creates restrictions on voter id so it must be six digits with no letters
        self.VoterID.setMaxLength(6)
        self.VoterID.setValidator(QIntValidator(0, 999999))
        self.VoterID.setPlaceholderText('Please enter your Voter ID')
        self.Submit.clicked.connect(self.submit_vote)

        # CSV viewer window
        self.csv_viewer = QDialog(self)
        self.csv_viewer.setWindowTitle('Voting Log')
        self.csv_viewer.resize(400, 300)
        layout = QVBoxLayout(self.csv_viewer)
        self.csv_table = QTableWidget()
        layout.addWidget(self.csv_table)
        self.csv_viewer.show()

        # Refresh the CSV view every second
        self.timer = QTimer()
        self.timer.timeout.connect(self.refresh_csv_view)
        self.timer.start(1000)
        self.refresh_csv_view()

    def refresh_csv_view(self):
        if not os.path.exists(CSV_FILE):
            return
        with open(CSV_FILE, newline='') as file:
            rows = list(csv.reader(file))
        if not rows:
            return
        self.csv_table.setRowCount(len(rows) - 1)
        self.csv_table.setColumnCount(len(rows[0]))
        self.csv_table.setHorizontalHeaderLabels(rows[0])
        for r, row in enumerate(rows[1:]):
            for c, val in enumerate(row):
                self.csv_table.setItem(r, c, QTableWidgetItem(val))
        self.csv_table.resizeColumnsToContents()

    def submit_vote(self):
        voter_id = self.VoterID.text().strip()

        # Gets voter affiliation and candidate
        if self.Democrat.isChecked():
            party = 'Democrat'
        elif self.Republican.isChecked():
            party = 'Republican'
        else:
            party = None

        if self.Jessie.isChecked():
            candidate = 'Jessie'
        elif self.James.isChecked():
            candidate = 'James'
        elif self.Ruben.isChecked():
            candidate = 'Ruben'
        else:
            candidate = None

        # Validates all fields are filled or selected
        if len(voter_id) != 6:
            QMessageBox.warning(self, 'Invalid Voter ID', 'Please enter your 6-digit Voter ID')
            return
        if party is None:
            QMessageBox.warning(self, 'Missing Info', 'Please select your party affiliation')
            return
        if candidate is None:
            QMessageBox.warning(self, 'Missing Info', 'Please select a candidate')
            return

        # Logs vote in CSV file
        with open(CSV_FILE, 'a', newline='') as file:
            writer = csv.writer(file)
            writer.writerow([voter_id, party, candidate])
        QMessageBox.information(self, 'Voting Successful', 'Your vote has been recorded')
        self.refresh_csv_view()
        self.clear_form()

    #Clears form for users
    def clear_form(self):
        self.VoterID.clear()
        self.party_group.setExclusive(False)
        self.Democrat.setChecked(False)
        self.Republican.setChecked(False)
        self.party_group.setExclusive(True)

        self.candidate_group.setExclusive(False)
        self.Jessie.setChecked(False)
        self.James.setChecked(False)
        self.Ruben.setChecked(False)
        self.candidate_group.setExclusive(True)
