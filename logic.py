from PyQt6.QtWidgets import *
from gui import *
from incidents import Incident, IncidentLog, INCIDENT_TYPES
from storage import load_incidents, append_incident, rewrite_all


class Logic(QMainWindow, Ui_IncidentWindow):
    """Connects the incident tracker window to the incident log and the CSV file."""

    def __init__(self) -> None:
        """Build the window, connect the widgets, and load any saved incidents."""
        super().__init__()
        self.setupUi(self)

        self.__log = IncidentLog()
        self.__count_labels = {
            'Phishing': self.phishingCountLabel,
            'Malware': self.malwareCountLabel,
            'Failed Login': self.failedLoginCountLabel,
            'Other': self.otherCountLabel,
        }
        self.historyTable.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )

        self.logButton.clicked.connect(lambda: self.log_incident())
        self.deleteButton.clicked.connect(lambda: self.delete_last())
        self.filterCombo.currentTextChanged.connect(lambda: self.refresh_display())

        self.load_saved_incidents()

    def load_saved_incidents(self) -> None:
        """Load incidents from the CSV file into the log and show them."""
        try:
            incidents, skipped = load_incidents()
        except (OSError, ValueError) as error:
            self.show_status(f'Could not read incidents.csv: {error}', is_error=True)
            return

        for incident in incidents:
            self.__log.add(incident)
        self.refresh_display()

        message = f'Loaded {len(incidents)} saved incident(s).'
        if skipped > 0:
            message += f' Skipped {skipped} unreadable row(s).'
        self.show_status(message)

    def log_incident(self) -> None:
        """Validate the form, save the new incident to the CSV file, and show it."""
        try:
            incident = Incident(
                self.typeCombo.currentText(),
                self.severityCombo.currentText(),
                self.notesInput.text(),
            )
        except ValueError as error:
            self.show_status(str(error), is_error=True)
            return

        try:
            append_incident(incident)
        except OSError as error:
            self.show_status(f'Could not save the incident: {error}', is_error=True)
            return

        self.__log.add(incident)
        self.notesInput.clear()
        self.refresh_display()
        self.historyTable.scrollToBottom()
        self.show_status(
            f'Logged {incident.get_severity()} severity {incident.get_type()} incident.'
        )

    def delete_last(self) -> None:
        """Remove the most recent incident from the log and from the CSV file."""
        if self.__log.get_total() == 0:
            self.show_status('There are no incidents to delete.', is_error=True)
            return

        # Save the shorter list first, so the screen and the file never disagree.
        remaining = self.__log.get_all()[:-1]
        try:
            rewrite_all(remaining)
        except OSError as error:
            self.show_status(f'Could not update the file: {error}', is_error=True)
            return

        removed = self.__log.remove_last()
        self.refresh_display()
        self.show_status(f'Deleted the last entry ({removed.get_type()}).')

    def refresh_display(self) -> None:
        """Update the counts, the most common type, and the history table."""
        for incident_type in INCIDENT_TYPES:
            count = self.__log.count_for(incident_type)
            self.__count_labels[incident_type].setText(f'{incident_type}: {count}')
        self.totalCountLabel.setText(f'Total: {self.__log.get_total()}')
        self.mostCommonLabel.setText(f'Most common: {self.__log.get_most_common()}')

        shown = self.__log.get_filtered(self.filterCombo.currentText())
        self.historyTable.setRowCount(len(shown))
        for row_index, incident in enumerate(shown):
            values = (
                incident.get_logged_at(),
                incident.get_type(),
                incident.get_severity(),
                incident.get_notes(),
            )
            for column_index, value in enumerate(values):
                self.historyTable.setItem(
                    row_index, column_index, QTableWidgetItem(value)
                )

    def show_status(self, message: str, is_error: bool = False) -> None:
        """Show a message on the status line, in red if it is an error."""
        self.statusLabel.setStyleSheet('color: red;' if is_error else '')
        self.statusLabel.setText(message)