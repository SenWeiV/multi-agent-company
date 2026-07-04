## ADDED Requirements

### Requirement: Cancellation token lifecycle
The system SHALL register a cancellation token when a phase discussion starts and SHALL unregister it when the discussion ends, regardless of whether it ended normally, by cancellation, or by exception.

#### Scenario: Token unregistered after normal completion
- **WHEN** a phase discussion `run()` returns normally
- **THEN** the thread's token is removed from the active-run registry
- **AND** `registry.is_active(thread_id)` returns `False`

#### Scenario: Token unregistered after exception
- **WHEN** a phase discussion `run()` raises an exception
- **THEN** the token is still removed from the registry via a `finally` block
- **AND** `registry.is_active(thread_id)` returns `False`

#### Scenario: Superseded run cancels the prior token
- **WHEN** a new discussion registers a token for a thread that already has an active token
- **THEN** the prior token is cancelled with reason `superseded_by_new_run`

### Requirement: Cancellation stops further work and cost
The system SHALL stop generating further LLM turns once a running phase discussion is cancelled, and cancellation SHALL be triggerable by both `/reset` and `/end`.

#### Scenario: /reset cancels the active discussion
- **WHEN** a user sends `/reset` during an active phase discussion
- **THEN** the active run's token is cancelled with reason `reset_command`
- **AND** the orchestrator stops before the next turn's LLM call

#### Scenario: /end cancels the active discussion
- **WHEN** a user sends `/end` during an active phase discussion
- **THEN** the active run's token is cancelled
- **AND** no further agent turns are generated for that thread

### Requirement: Cancelled discussion does not pollute the trace
The system SHALL NOT append an auto-summary phase after a discussion has been cancelled, and SHALL NOT record a cancelled or turn-limit-terminated phase as COMPLETED.

#### Scenario: No phantom summary after cancellation
- **WHEN** the phase loop breaks because the run was cancelled
- **THEN** `_maybe_auto_summary` does not create or execute a summary phase
- **AND** no `auto_summary_phase` trace event is emitted

#### Scenario: Cancelled phase records a cancelled terminal status
- **WHEN** a phase's turn loop exits because the run was cancelled
- **THEN** the phase status is recorded as cancelled (not COMPLETED)

#### Scenario: Turn-limit phase records forced completion, not clean completion
- **WHEN** a phase exits because it hit the turn limit without a PHASE_COMPLETE signal
- **THEN** the phase is recorded with a forced-completion trace event rather than a clean lead-signalled completion

### Requirement: Phase completion detection is robust to reply object shape
The system SHALL treat a reply as phase-complete only when the parsed phase signal or an explicit boolean `phase_complete` field says so, and SHALL NOT be misled by non-boolean attribute values.

#### Scenario: Reply without explicit completion does not end the phase
- **WHEN** a lead reply has no `PHASE_COMPLETE` signal and its `phase_complete` attribute is unset or non-boolean
- **THEN** the phase does not terminate on that turn
- **AND** remaining participants still get to speak
