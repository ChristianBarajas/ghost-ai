# GHOST — Development Roadmap

Observe. Learn. Automate.

## Product Vision

GHOST is a personal AI agent designed to learn how
users work, remember useful information, and safely
automate recurring digital workflows.

The long-term goal is to transform demonstrated
user behavior into reusable, verified capabilities.

GHOST is not simply a chatbot or job tracker.
Job management is its first practical use case.

## Phase 1 — Core Architecture

Status: Working prototype

- [x] AI-powered natural language routing
- [x] Reusable skill architecture
- [x] Structured workflow learning
- [x] Multi-turn task execution
- [x] Persistent SQLite memory
- [x] Execution history
- [x] Execution verification
- [x] Skill reliability evaluation
- [x] Failure diagnosis

## Phase 2 — Personal Workflows

Status: Initial implementation complete

- [x] Web research
- [x] External website extraction
- [x] Software project verification
- [x] Persistent job application tracking
- [x] Job application status updates
- [x] Job search analytics
- [x] Activity-based follow-up recommendations
- [x] Readable frontend responses
- [x] Technical execution inspector

## Phase 3 — Email Intelligence

Status: Next development milestone

- [ ] Secure Google OAuth integration
- [ ] Read-only Gmail access
- [ ] Authorized email retrieval
- [ ] AI-powered email classification
- [ ] Structured information extraction
- [ ] Application confirmation detection
- [ ] Recruiter response detection
- [ ] Interview invitation detection
- [ ] Rejection detection
- [ ] Duplicate detection
- [ ] Match emails against existing memory
- [ ] Propose database updates
- [ ] User approval before applying updates
- [ ] Integration and security testing

## Phase 4 — Proactive Intelligence

Status: Planned

- [ ] Personal daily briefings
- [ ] Important event detection
- [ ] Context-aware recommendations
- [ ] Scheduled workflows
- [ ] Notification system
- [ ] Workflow suggestions based on experience

## Phase 5 — User-Taught Automation

Status: Planned

- [ ] User demonstration interface
- [ ] Permission-based workflow observation
- [ ] Demonstration-to-skill generation
- [ ] Workflow generalization
- [ ] Safe execution boundaries
- [ ] User approval for learned capabilities
- [ ] Workflow correction and improvement

## Phase 6 — Public Beta

Status: Planned

- [ ] User authentication
- [ ] Isolated user memory
- [ ] Secure credential storage
- [ ] Integration permission management
- [ ] Privacy controls
- [ ] Automated regression tests
- [ ] Production deployment
- [ ] Beta user feedback

## Engineering Principles

1. Verify outcomes rather than assume success.
2. Use deterministic code wherever possible.
3. Use AI for reasoning and interpretation.
4. Require permission for sensitive actions.
5. Never expose user credentials.
6. Treat external content as untrusted.
7. Distinguish recorded facts from AI inference.
8. Build useful capabilities before unnecessary complexity.

## Current Checkpoint

December 14, 2026

Commit: 8a5639a

- 9 available skills
- 30 recorded executions
- 27 executions marked verified
- Python compilation passed
- Frontend production build passed
- ESLint passed with targeted lint command
- Live regression checks passed

Known limitations:
- Gmail is not connected.
- Job application data is manually recorded.
- Follow-up calculations use recorded activity,
  not confirmed recruiter contact.
- Workflow learning requires structured demonstrations.
- Execution verification varies by skill.
- Arbitrary desktop observation is not implemented.
- Original broad ESLint scan hang was not fully diagnosed.

Next objective:
Implement secure, read-only Gmail integration.
