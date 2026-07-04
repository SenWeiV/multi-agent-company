## ADDED Requirements

### Requirement: Webhook acknowledges within the provider timeout
The system SHALL acknowledge a Feishu `/events` webhook within Feishu's response timeout window by decoupling acknowledgement from full message processing.

#### Scenario: URL verification returns immediately
- **WHEN** a `url_verification` challenge payload is received
- **THEN** the system returns the challenge synchronously without background processing

#### Scenario: Normal event acknowledged before processing completes
- **WHEN** a normal message event is received
- **THEN** the system schedules processing in the background and returns HTTP 200 promptly
- **AND** the response does not wait for phase orchestration (which may take minutes) to finish

#### Scenario: Duplicate delivery is deduplicated
- **WHEN** Feishu redelivers an event with the same message id
- **THEN** the system does not process the same source message twice
