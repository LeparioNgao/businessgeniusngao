# Document Filing Automation Proposal

Hello,

The firm's intake folder can become difficult to use when scans, signed contracts, court filings, and correspondence arrive throughout the week. I propose a local filing desk that previews a sort, files documents into the agreed folders, and leaves a timestamped record of each move, so staff spend less time filing and can trace where a document was placed.

The Flask interface and command-line utility will categorize files by extension into `Contracts/`, `Evidence/`, `Filings/`, `Correspondence/`, and `Other/`. The web interface previews proposed changes without altering the folder, then moves files only after a staff member reviews the list and explicitly confirms. The log records each successful move with its timestamp and original and destination paths. Existing folders will be left intact, and duplicate filenames will be preserved with a numbered suffix instead of being overwritten. Gunicorn will serve the local Flask app on the workstation.

Deliverables include the Flask filing desk, JSON preview and apply routes, Gunicorn run configuration, the Python command-line utility, a usage and handover README, a timestamped log format, and automated tests using synthetic documents. The estimate assumes one workstation and one locally accessible target folder; the tool classifies by file extension and does not inspect document contents. The first release is local-only and is not exposed as a public service.

**Fee and timeline:** KES 22,000 fixed fee, delivered within three working days after approval and receipt of the target-folder details. Payment is 50% to begin and 50% on delivery confirmation. This includes basic setup guidance and one handover session. Public hosting, authentication for multiple users, integrations, OCR, or changes to the classification rules are not included and can be quoted separately.

Please confirm whether the folder is local or shared and that staff should review a preview before any files are moved. If you approve these assumptions, I can begin setup.