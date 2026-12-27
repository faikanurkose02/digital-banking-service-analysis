# Software requirements specification
## Business context
A fictional bank's support team receives requests from multiple channels. The proposed portal creates a single auditable request record. This is a case-study prototype; it does not access real accounts, balances, payments or personal information.

**Stakeholders:** customer, service agent, operations manager, engineering and QA. Discovery assumptions are fictional and should be validated in real stakeholder interviews.

**Objectives:** centralize intake; prevent cross-customer disclosure; maintain traceable status changes. Proposed success measures: 95% of eligible demo requests recorded, 100% of accepted state transitions logged, 0 cross-customer reads in acceptance tests. Targets are hypotheses, not observed bank performance.

**In scope:** create/list/detail and status change for support cases. **Out of scope:** payments, identity verification, real statement retrieval, production integration, notifications, attachment handling.

| ID | Priority | Requirement | Acceptance criteria |
|---|---|---|---|
| FR-01 | Must | Customer creates valid request | Given a valid category and description of 10–300 characters, POST returns 201 and OPEN |
| FR-02 | Must | Customers see only their own requests | Other customer's identifier returns 404; lists exclude other customers |
| FR-03 | Must | Agent manages allowed transitions | OPEN → IN_PROGRESS → RESOLVED; invalid transition returns 409 |
| FR-04 | Must | Customer can cancel open request | OPEN → CANCELLED by owner; other changes return 403 |
| FR-05 | Must | Audit each successful state change | Initial event and accepted transitions recorded in sequence |
| FR-06 | Must | Resolution has a note | Empty resolution note returns 422 |
| FR-07 | Should | Filter requests by status | Optional status query returns matching visible items only |
| NFR-01 | Must | Atomic audit and status update | Request and event are committed in one database transaction |
| NFR-02 | Must | Validate input and parameterize SQL | Invalid categories and unknown demo actors rejected |
| NFR-03 | Must before production | Real role-based authentication and encryption | Proposed future control; not implemented in prototype |
| NFR-04 | Should | API discoverability | Machine-readable OpenAPI and interactive documentation available |
| NFR-05 | Should | Performance | Proposed p95 <300 ms for 100 concurrent reads; not load-tested |

## Rules
- Terminal states RESOLVED/CANCELLED cannot reopen. Support policy changes require a new version of the requirements.
- Agent can cancel active cases; owner can cancel OPEN only.
- Resolution note mandatory; no personal information should be supplied to this demo.
- For out-of-scope identity handling, production design requires a trusted identity provider, authorization checks, transport security, logging retention and independent security review.

## User stories
- US-01: As a customer, I want to submit a categorized request so I can track its progress. (FR-01)
- US-02: As a customer, I want to see only my own cases so my privacy is respected. (FR-02)
- US-03: As an agent, I want to move cases through valid states with a resolution note. (FR-03/06)
- US-04: As a customer, I want to cancel a new request when support is no longer needed. (FR-04)
- US-05: As a reviewer, I want to see the event trail so I can check lifecycle integrity. (FR-05)

## Release acceptance
Demo may be accepted when automated UAT cases pass and stakeholder assumptions are acknowledged. No production security or performance sign-off is implied.
