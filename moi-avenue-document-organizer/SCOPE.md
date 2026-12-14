# Scope Agreement

## Included
- A Python command-line tool that organizes files directly inside one selected folder.
- A local Flask interface with a home page, JSON preview endpoint, and confirmed apply endpoint, served by Gunicorn on loopback.
- A configured intake folder selected through `FILE_ORGANIZER_ROOT` or the bundled synthetic inbox; browser requests cannot choose arbitrary paths.
- CSRF validation and explicit confirmation before the web interface applies a sort.
- The agreed extension mapping for Contracts, Evidence, Filings, Correspondence, and Other.
- Non-mutating preview by default; `--apply` is required to move files.
- An append-only `sort_log.txt` containing a local timestamp and absolute source and destination paths for each successful move.
- Collision handling that adds a numbered suffix rather than overwriting an existing file.
- Synthetic test coverage, README, setup instructions, and one handover session.

## Excluded
- Reading document contents, OCR, legal review, or deciding categories from text.
- Public hosting, network exposure, multi-user authentication, recursive sorting of nested folders, cloud integrations, email ingestion, scheduled jobs, or multi-workstation deployment.
- Changes to the firm's retention, backup, access-control, or records-management policies.

## Client Responsibilities
- Provide the target folder location and confirm local/shared-drive access.
- Keep an independent backup and review the preview before applying a sort.
- Confirm the extension rules and the staff member authorized to operate the tool.

## Commercial Terms
- Fixed fee: KES 22,000.
- Deposit: KES 11,000 before work begins; balance: KES 11,000 after delivery and client review.
- Start: upon approval, deposit, and receipt of folder details.
- Delivery: within three working days after those prerequisites.
- Defects in the agreed behavior are bug fixes. New features or changed requirements after delivery will be acknowledged and quoted separately before work starts.