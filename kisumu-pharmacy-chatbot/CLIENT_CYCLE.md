# Kisumu Pharmacy Chatbot — Client Cycle

## Stage 1: Brief Analysis

**Problem:** Pharmacy customers need quick, consistent answers to common questions while staff time is limited.

**Deliverable:** A command-line chatbot that retains recent context and answers pharmacy-service questions using approved information.

**Success criteria:** Clear responses, follow-up context, graceful API and input failures, safe scope, offline tests, and explicit confirmation requirements for medicine advice.

**Reasonable assumptions:**
- The first version is an internal demonstration, not a medical diagnosis service.
- Approved pharmacy details are supplied by staff.
- Medicine stock and availability are not guaranteed until staff confirm them.
- Conversation history is limited to the current session.

## Stage 2: Clarifying Question

> Should this chatbot initially answer only the approved FAQs and service process, or may it discuss individual medicine suitability with staff confirmation?

Assuming no written reply, the first version will answer approved FAQs only and direct health questions to a pharmacist.

## Stage 3: Proposal

Hello,

I understand that the pharmacy wants a reliable conversational assistant for frequently asked questions while keeping staff review as the final authority for health and medicine decisions.

I will build a command-line chatbot that uses approved pharmacy information, retains recent conversation context, handles API and input failures, and clearly directs individual medical questions to a pharmacist.

**Deliverables:** Working chatbot, approved prompt setup, offline scripted conversation mode, automated tests, setup instructions, and safe-use guidance.

**Fee and timeline:** KES 18,000, delivery within 5 working days after the approved FAQ content is supplied. Payment: 50% deposit and 50% on delivery confirmation.

The first version will not provide diagnoses, dispense medicines, or replace pharmacist review. Shall I proceed?

## Stage 4: Scope

**Included:** Conversational FAQ responses, limited recent history, safe redirects, live API mode, offline demonstration mode, and automated tests.

**Not included:** Medical diagnosis, prescription verification, stock-system integration, WhatsApp or website deployment, patient-record storage, or 24-hour operations support.

**Client provides:** Approved FAQ content, opening and closing hours, fulfilment rules, safety wording, and API credentials.

## Stage 5: Build and Validation

- Added recent conversation context.
- Separated live and offline test behaviour.
- Added automated mocked tests.
- Added a clear limitation that supplied pharmacy details require staff confirmation.

## Stage 6: Delivery Message

Hello,

The Kisumu Pharmacy Chatbot is ready for acceptance review. It answers approved service questions, remembers the recent conversation, and directs individual medical questions to a pharmacist.

Please test both the normal FAQ flow and the offline test mode. The README contains setup and usage instructions. Confirm once approved pharmacy details are visible as required.

## Stage 7: Revision Response

Connecting the chatbot to medicine stock or patient records would be a new feature, not a bug fix. It also adds security and data-protection decisions. I can quote that separately after confirming the stock system and required access controls.
