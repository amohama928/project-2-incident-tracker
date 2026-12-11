# Inspiration from Lab 1 (tally votes) only for the vote-counting idea.
# Everything else is different: severity levels, a history table, filtering,
# delete last entry, input validation, and saving/loading from a CSV file.

from datetime import datetime

INCIDENT_TYPES = ['Phishing', 'Malware', 'Failed Login', 'Other']
SEVERITIES = ['Low', 'Medium', 'High']
MAX_NOTES_LENGTH = 60
TIME_FORMAT = '%Y-%m-%d %H:%M:%S'
SHOW_ALL = 'All'


class Incident:
    """One logged security incident: when it happened, its type, severity and notes."""

    def __init__(
        self,
        incident_type: str,
        severity: str,
        notes: str = '',
        logged_at: str | None = None,
    ) -> None:
        """Validate the values and store them in private variables.

        If logged_at is not given, the current date and time are used. Raises
        ValueError if the type, severity, notes or time are not valid.
        """
        if incident_type not in INCIDENT_TYPES:
            raise ValueError(f'Type must be one of: {", ".join(INCIDENT_TYPES)}.')
        if severity not in SEVERITIES:
            raise ValueError(f'Severity must be one of: {", ".join(SEVERITIES)}.')

        notes = notes.strip()
        if severity == 'High' and notes == '':
            raise ValueError('High severity incidents need a note.')

        if len(notes) > MAX_NOTES_LENGTH:
            raise ValueError(f'Notes must be {MAX_NOTES_LENGTH} characters or fewer.')

        if logged_at is None:
            logged_at = datetime.now().strftime(TIME_FORMAT)
        else:
            # Raises ValueError if the saved time is not in the expected format.
            datetime.strptime(logged_at, TIME_FORMAT)

        self.__incident_type = incident_type
        self.__severity = severity
        self.__notes = notes
        self.__logged_at = logged_at

    def get_type(self) -> str:
        """Return the incident type."""
        return self.__incident_type

    def get_severity(self) -> str:
        """Return the severity level."""
        return self.__severity

    def get_notes(self) -> str:
        """Return the notes."""
        return self.__notes

    def get_logged_at(self) -> str:
        """Return the date and time the incident was logged."""
        return self.__logged_at

    def to_row(self) -> list[str]:
        """Return the incident as a list of strings, in CSV column order."""
        return [self.__logged_at, self.__incident_type, self.__severity, self.__notes]


class IncidentLog:
    """Keeps all incidents in order and answers questions about them."""

    def __init__(self) -> None:
        """Start with an empty, private list of incidents."""
        self.__incidents: list[Incident] = []

    def add(self, incident: Incident) -> None:
        """Add an incident to the end of the log."""
        self.__incidents.append(incident)

    def remove_last(self) -> Incident:
        """Remove and return the most recent incident.

        Raises ValueError if the log is empty.
        """
        if len(self.__incidents) == 0:
            raise ValueError('There are no incidents to delete.')
        return self.__incidents.pop()

    def get_all(self) -> list[Incident]:
        """Return a copy of the list so outside code cannot change the log."""
        return list(self.__incidents)

    def get_filtered(self, incident_type: str) -> list[Incident]:
        """Return the incidents of one type, or all of them if SHOW_ALL is given."""
        if incident_type == SHOW_ALL:
            return self.get_all()
        return [i for i in self.__incidents if i.get_type() == incident_type]

    def count_for(self, incident_type: str) -> int:
        """Return how many incidents of the given type were logged."""
        return len(self.get_filtered(incident_type))

    def get_total(self) -> int:
        """Return the total number of incidents."""
        return len(self.__incidents)

    def get_most_common(self) -> str:
        """Return the type with the most incidents, or '-' if the log is empty.

        If two types are tied, the one listed first in INCIDENT_TYPES wins.
        """
        if self.get_total() == 0:
            return '-'
        return max(INCIDENT_TYPES, key=self.count_for)