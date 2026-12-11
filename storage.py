import csv
from pathlib import Path

from incidents import Incident

CSV_PATH = Path(__file__).with_name('incidents.csv')
HEADER = ['logged_at', 'type', 'severity', 'notes']


def load_incidents(path: Path = CSV_PATH) -> tuple[list[Incident], int]:
    """Read every saved incident from the CSV file.

    Returns the incidents and the number of rows that were skipped because
    they were unreadable. A missing file is not an error: it just means
    nothing has been saved yet. Raises OSError if the file cannot be opened
    and ValueError if the file is damaged.
    """
    if not path.exists():
        return [], 0

    incidents: list[Incident] = []
    skipped = 0
    try:
        with open(path, 'r', newline='', encoding='utf-8') as file:
            for row in csv.DictReader(file):
                try:
                    if not row['logged_at']:
                        raise ValueError('Missing time.')
                    incidents.append(
                        Incident(row['type'], row['severity'], row['notes'], row['logged_at'])
                    )
                except (KeyError, ValueError, AttributeError):
                    skipped += 1
    except csv.Error:
        raise ValueError('The incidents file is damaged.')
    return incidents, skipped


def append_incident(incident: Incident, path: Path = CSV_PATH) -> None:
    """Add one incident to the end of the CSV file.

    The header row is written first if the file is new or empty. Raises
    OSError if the file cannot be written (for example, if it is open in
    another program).
    """
    needs_header = (not path.exists()) or path.stat().st_size == 0
    with open(path, 'a', newline='', encoding='utf-8') as file:
        writer = csv.writer(file)
        if needs_header:
            writer.writerow(HEADER)
        writer.writerow(incident.to_row())


def rewrite_all(incidents: list[Incident], path: Path = CSV_PATH) -> None:
    """Replace the whole CSV file with the given incidents (used after a delete).

    Raises OSError if the file cannot be written.
    """
    with open(path, 'w', newline='', encoding='utf-8') as file:
        writer = csv.writer(file)
        writer.writerow(HEADER)
        for incident in incidents:
            writer.writerow(incident.to_row())