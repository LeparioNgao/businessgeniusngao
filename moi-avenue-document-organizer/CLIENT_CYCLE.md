# Client Cycle

## Brief Analysis
The firm receives roughly 200 client documents per week in one folder and needs a repeatable way to file them by document type.

**Deliverable:** A local Flask filing desk served by Gunicorn, a command-line organizer, timestamped move log, usage instructions, and synthetic-file tests.

**Success criteria:** The five requested categories are correct; preview mode makes no changes; apply mode moves supported and unknown files without overwriting name collisions; each successful move is logged.

**Deadline and budget:** Not specified in the brief. Updated proposal assumption: three working days after approval, KES 22,000 fixed fee.

## Clarifying Question
Is the target folder on a local workstation or a shared/network drive, and may the tool move files there after a staff member reviews its preview?

**Assumption:** The first version runs on one workstation against a locally accessible folder; staff review the preview before applying changes. The service binds to loopback and is not publicly deployed. Public access would require a separate authentication and storage design.

## Proposal and Scope
See `PROPOSAL.md` and `SCOPE.md`.

## Build and Validation
The shared organizer supports all requested extensions, preserves filename collisions with numbered suffixes, skips existing subfolders and its own log, and appends JSON Lines move records. The Flask interface offers a read-only JSON preview and requires a session token and explicit confirmation to apply. The test suite uses synthetic mixed files to verify CLI and web preview, apply, logging, collision handling, and invalid-folder behavior.

## Delivery and Sign-off
See `DELIVERY_MESSAGE.md`. Delivery is awaiting client review and written sign-off.

## Revisions
See `REVISION_RESPONSE.md` for the distinction between an in-scope defect and a separately quoted feature.