# Ngao Roofing Opportunity & Content Radar — Client Cycle

## Stage 1: Brief Analysis

**Problem:** Ngao wants to find useful public roofing opportunities, create content that responds to real customer interests, and learn from sales outcomes and post engagement.

**Expected deliverable:** A local Python tool that collects approved public opportunity listings, stores them with source links, accepts manually recorded post metrics and sales outcomes, and produces a comparison report.

**Users:** Ngao's marketing and sales staff.

**Success criteria:** New public listings can be parsed without duplicate URLs; users can record content and sales results; the report separates engagement from commercial outcomes; invalid or unapproved hosts are rejected.

**Unknown:** Approved sites, content channels, measurement definitions, deployment preference, deadline, and production budget have not been provided.

## Stage 2: Clarifying Question and Assumption

> Which public sources and content channels does Ngao have permission to monitor, and who will record post and sales metrics?

Until answered, this MVP uses an empty source allow-list, accepts performance metrics by manual entry, and runs locally. No live sites are configured.

## Stage 3: Proposal

See `PROPOSAL.md`. The production estimate is a draft and requires written approval after the source list and reporting cadence are confirmed.

## Stage 4: Scope

The current local prototype includes configurable single-page HTTPS scraping, CSV storage, manual content and outcome entry, deduplication by source URL, and a Markdown summary. It excludes live-source configuration, social-network scraping, personal-data collection, CRM write access, scheduling, hosting, and automated sales attribution. See `SCOPE.md`.

## Stage 5: Build and Validation

- Added configurable CSS parsing with host and HTTPS checks.
- Added manual content entry and engagement/sales feedback fields.
- Added a report that presents content engagement and opportunity outcomes separately.
- Added offline sample data and tests for parsing, host validation, deduplication, feedback, and report calculations.
- Runtime tests require installing `requirements.txt` in the active Python environment.

## Stage 6: Delivery

See `DELIVERY_MESSAGE.md`. The source configuration ships empty; Ngao must approve and configure sources before live scraping.

## Stage 7: Revisions

Bug fixes to the delivered MVP are distinct from new source integrations, scheduled runs, dashboards, CRM automation, or social integrations. See `REVISION_RESPONSE.md`.