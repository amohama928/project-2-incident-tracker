# Security Incident Tracker

A desktop app for logging security incidents. Choose a type and severity, add an optional note, and the app keeps a running count for each type, shows a history table, and saves everything to incidents.csv.

Inspiration from Lab 1 (tally votes) only for the vote-counting idea. Everything else is different: severity levels, a history table, filtering, delete last entry, input validation, and saving/loading from a CSV file.

## Run it
1. Install PyQt6: `python -m pip install -r requirements.txt`
2. Run `main.py`

incidents.csv is created the first time you log an incident, and it is loaded again each time the app opens.

## Features
- Log an incident by type (Phishing, Malware, Failed Login, Other) and severity (Low, Medium, High)
- Counts for each type, the total, and the most common type
- History table with a filter by type
- Delete the last entry (also removes it from the CSV file)
- Input validation and error messages instead of crashes

## Files
- `main.py`: starts the app
- `gui.py`: generated from `incident_window.ui` with pyuic6 (Qt Designer is only needed to edit the layout, not to run the app)
- `incident_window.ui`: the Qt Designer layout file
- `logic.py`: button events, the filter, and messages
- `incidents.py`: the Incident and IncidentLog classes
- `storage.py`: reads and writes incidents.csv