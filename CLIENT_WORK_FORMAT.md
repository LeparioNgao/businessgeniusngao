# Standard Client-Ready Exercise Format

Every exercise is treated as a small real-world client engagement, not an isolated coding lesson.

## Required cycle for every exercise

1. **Brief Analysis**
   - Restate the client's problem.
   - Identify the deliverable, deadline, budget, users, and success criteria.
   - List unclear requirements and reasonable assumptions.

2. **Clarifying Question**
   - Ask the one question that would most change the solution.
   - State the assumption to use if the client does not reply before delivery.

3. **Proposal**
   - Use a client-facing proposal of 200-400 words:
     - Problem-focused opening
     - Understanding
     - Proposed approach
     - Deliverables
     - Specific price and timeline
     - Scope assumptions
     - Payment terms
     - Clear call to action

4. **Scope Agreement**
   - Define included items.
   - Define explicitly excluded items.
   - State client responsibilities.
   - State deposit, balance, start date, and delivery date.
   - State that new features requested after delivery will be quoted separately.

5. **Build**
   - Build only what is in scope.
   - Validate normal inputs and failure cases.
   - Keep credentials in environment variables or `.env` files.
   - Separate live and offline/test behaviour where appropriate.

6. **Package for Delivery**
   - Clean code and remove debug code.
   - Add or update README instructions.
   - Provide setup, run, test, and example-output information.
   - Add an honest limitations and assumptions section.
   - Tag the delivery version and document the delivery message.

7. **Delivery and Sign-off**
   - Send a concise delivery message naming the deliverables and testing steps.
   - Ask for written sign-off or confirmation.
   - Do not treat silence as approval.

8. **Revision Response**
   - Identify whether a request is a bug fix or a new feature.
   - Bug fixes covered by the agreement are handled promptly.
   - New features outside scope receive an acknowledgement and a separate quote.

## Suggested files for each client-ready project

- `CLIENT_CYCLE.md`
- `PROPOSAL.md`
- `SCOPE.md`
- `DELIVERY_MESSAGE.md`
- `REVISION_RESPONSE.md`
- Updated `README.md`

## Presentation standard

Every completed exercise should be understandable by a paying client without explaining the lesson. Avoid labels such as “exercise,” “simulation,” or “practice” in client-facing documents. Reference them only in internal development notes.
