## ADDED Requirements

### Requirement: Quick ACK always produces a message
The system SHALL send a Quick ACK before an agent's main turn, and when the provider-direct ACK call fails or returns empty, the system SHALL fall back to a per-role static ACK template rather than returning nothing.

#### Scenario: Provider ACK succeeds
- **WHEN** the provider-direct ACK call returns text
- **THEN** that text is used as the Quick ACK

#### Scenario: Provider ACK fails, falls back to static template
- **WHEN** the provider-direct ACK call raises an exception or times out
- **THEN** the system returns a role-appropriate static ACK template (e.g., 收到，我来分析技术方案。 for the engineering role)
- **AND** the returned value is non-empty

#### Scenario: Fallback is best-effort and never blocks
- **WHEN** even the static fallback cannot be resolved for an unknown role
- **THEN** a generic static ACK (e.g., 收到，正在处理。) is returned
- **AND** the main agent turn still proceeds regardless of ACK outcome
