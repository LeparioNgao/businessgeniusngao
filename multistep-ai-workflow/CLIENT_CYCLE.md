# Kenyan Business Brief Workflow — Client Cycle

## Brief analysis

- Problem: A marketing agency needs consistent, decision-ready research briefs without manually repeating three separate AI tasks.
- Deliverable: A Python command that accepts a topic and returns a two-paragraph professional brief through research, summarization, and formatting stages.
- Users: Agency strategists, consultants, and account managers.
- Deadline: Portfolio delivery in the current lesson cycle.
- Budget: Not specified; use a one-time prototype estimate of KES 20,000 for a small agency setup.
- Success criteria: Three lesson topics run through all stages, provider failures identify the failed stage, and offline tests require no API key.
- Unclear requirements: Preferred model provider, live web access, source-verification policy, and document export format.

## Clarifying question and assumption

Question: Which model and publication workflow should the agency standardize on? Assumption: OpenAI is acceptable for the prototype, live facts remain subject to human source verification, and output is text for terminal or copy into existing documents.

## Scope status

Included: one CLI workflow, three separate functions, step-aware logging, offline fallback, automated tests, setup instructions, and client-facing handover documents.

Excluded: live web search, citations as structured references, database storage, authentication, document export, a web interface, and scheduled execution. These require separate estimates.
