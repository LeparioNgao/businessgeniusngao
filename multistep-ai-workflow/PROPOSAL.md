# Proposal — Kenyan Business Brief Workflow

We propose a repeatable AI workflow for producing clear, professionally formatted business briefs from a short topic request. The current process of researching, summarizing, and rewriting in separate steps can be inconsistent and difficult to audit. This delivery will convert that process into a transparent three-stage Python pipeline: research, five-point summary, and two-paragraph brief.

The workflow will accept a topic through the command line, keep each function independent for debugging or replacement, continue using an offline fallback when an API key is unavailable, and log failures with the exact failed stage and time. It will include automated tests for the recommended Kenyan market scenarios and clear setup instructions.

Deliverables include the workflow code, sample test topics, mocked automated tests, dependency and environment configuration, a README, and the supporting delivery documents. The illustrative one-time price is KES 20,000, with delivery targeted at 2 working days after agreed scope and API access. OpenAI usage charges are payable separately.

Assumptions: OpenAI credentials are supplied by the client, research output is reviewed by a person before publication, and no live web search or persistent storage is included. Work beyond this scope will be documented and separately quoted.

Payment terms: 50% deposit before build, 50% before final handover. Sign-off should confirm receipt and successful local testing. This proposal does not authorize publishing unverified AI-generated market facts.
