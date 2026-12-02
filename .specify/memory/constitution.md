<!--
Sync Impact Report
==================
Version change: (uninitialized template) → 1.0.0
Bump type rationale: Initial ratification. The constitution previously contained only
template placeholders, so this is the first substantive version.

Modified principles:
- Principle 1 placeholder → I. Code Quality
- Principle 2 placeholder → II. Testing Standards (NON-NEGOTIABLE)
- Principle 3 placeholder → III. User Experience Consistency
- Principle 4 placeholder → IV. Performance Requirements
- Principle 5 placeholder → removed (requested focus areas define four principles)

Added sections:
- Additional Constraints
- Development Workflow & Quality Gates
- Governance

Removed sections: None (template placeholders replaced)

Deferred TODOs:
- TODO(PROJECT_STACK): Application language, framework, and hosting stack are not yet
  defined in the repository. Technology-specific gates must be added once the stack
  is chosen.

Template sync:
- Template: constitution-template (source: core)
- Resolver: .specify/scripts/bash/resolve-template.sh constitution-template --json
-->

# Job Hunt Constitution

## Core Principles

### I. Code Quality

Code MUST be readable, cohesive, and maintainable by every contributor.

- All code MUST pass the project linter, formatter, and static type checks with zero
  errors and zero warnings; suppressions MUST be scoped to a line and justified in a
  comment.
- Every module MUST have a single, documented responsibility. Shared behavior MUST be
  extracted rather than duplicated; copy-paste of non-trivial logic is a review blocker.
- Public functions, APIs, and exported components MUST have accurate names and
  documentation covering purpose, inputs, outputs, and failure modes.
- Errors MUST be handled explicitly. Silent failures, swallowed exceptions, and
  unhandled promise rejections are prohibited.
- Dead code, commented-out blocks, debug logging, and unused dependencies MUST NOT be
  merged.
- Secrets and credentials MUST never be committed; configuration MUST come from
  environment variables or a secrets manager.
- Pull requests SHOULD be small and focused. Reviewers MUST verify behavior, not only
  style, and authors MUST address every blocking comment before merge.

**Rationale**: Quality defects compound faster than features. Enforced consistency keeps
the codebase changeable and lowers the cost of onboarding and incident response.

### II. Testing Standards (NON-NEGOTIABLE)

Tests are a deliverable, not an afterthought.

- Test-first development MUST be followed for new behavior: write a failing test,
  confirm it fails for the right reason, then implement until it passes.
- Every defect fix MUST include a regression test that fails before the fix and passes
  after it.
- The suite MUST cover three levels: unit tests for isolated logic, integration tests
  for boundaries (API contracts, database access, shared schemas), and end-to-end tests
  for critical user journeys.
- Line coverage MUST be at least 80% for core business logic, and no new code MAY
  reduce the overall coverage percentage. Coverage is a floor, not a substitute for
  meaningful assertions.
- API and schema changes MUST ship with contract tests. Inter-service or frontend/backend
  interfaces MUST be verified against the same contract definition.
- Tests MUST be deterministic and independent: no shared mutable state, no reliance on
  execution order, no live third-party calls without recorded fixtures or a sandbox.
- Tests that are flaky MUST be fixed or removed within one iteration; they MUST NOT be
  skipped indefinitely.
- The full test suite MUST pass before merge. Disabling or deleting a failing test to
  make CI green is prohibited.

**Rationale**: Tests are the executable specification of behavior and the safety net for
refactoring. Without them, every change is a gamble and regressions reach users.

### III. User Experience Consistency

Every user-facing surface MUST behave and look like one coherent product.

- Design tokens (color, spacing, typography, motion, radius) MUST be defined once in a
  shared source and consumed everywhere; hard-coded visual values in feature code are
  prohibited.
- Reusable UI components MUST come from the shared component library. A feature MUST NOT
  fork or locally re-implement an existing component to change its behavior.
- Every screen MUST define explicit loading, empty, error, and success states. A screen
  that can fail MUST show a recoverable error with a clear next action.
- Interaction patterns (navigation, forms, validation feedback, confirmation and
  destructive actions) MUST be consistent across features and documented in the design
  guidance.
- User-facing copy MUST be reviewed for tone and clarity and MUST avoid unexplained
  jargon. Errors MUST state what happened and what the user can do.
- All interfaces MUST meet WCAG 2.2 AA: keyboard operable, focus visible, semantic
  markup, sufficient contrast, and accessible names for controls.
- Dark patterns, deceptive defaults, and forced flows that block a user from leaving or
  cancelling are prohibited.
- User-visible changes MUST be validated against the design system and accessibility
  checks before release.

**Rationale**: Inconsistency erodes trust and increases support cost. A single shared
vocabulary of components and patterns makes the product predictable and accessible.

### IV. Performance Requirements

Performance is a functional requirement with explicit budgets.

- Web pages MUST reach Largest Contentful Paint (LCP) ≤ 2.5s and Interaction to Next
  Paint (INP) ≤ 200ms at the 75th percentile on a mid-range mobile device and network.
- Initial JavaScript shipped for any route MUST NOT exceed 200KB gzipped; additions that
  exceed a budget MUST be justified, approved in review, and recorded.
- Backend read endpoints MUST respond within p95 ≤ 300ms and write endpoints within
  p95 ≤ 500ms at expected peak load, excluding documented third-party latency.
- Database queries on request paths MUST use indexed access; unbounded scans, N+1 query
  patterns, and missing pagination are review blockers.
- Images and media MUST be served in modern formats, responsive sizes, and lazy-loaded
  below the fold.
- Every release MUST include performance evidence (lab measurement or production
  telemetry) for changed critical paths; regressions greater than 10% against the
  previous release MUST block release until resolved or explicitly accepted.
- Caching, background work, and rate limiting MUST be defined for any endpoint or job
  that is expensive or user-triggered repeatedly.

**Rationale**: Users abandon slow products, and performance degrades gradually unless it
is measured and budgeted. Explicit thresholds turn "make it fast" into a testable gate.

## Additional Constraints

- **Security and privacy**: All input MUST be validated server-side. Authentication and
  authorization MUST be enforced at the boundary, not only in the UI. Personal data MUST
  be minimized, encrypted in transit, and never logged in plaintext.
- **Dependencies**: New dependencies MUST be actively maintained, license-compatible,
  and justified against building the capability in-house. Vulnerable dependencies MUST
  be patched or removed before release.
- **Observability**: Critical paths MUST emit structured logs and metrics sufficient to
  diagnose failures without reproducing them locally. Logs MUST NOT contain secrets or
  personal data.
- **Accessibility and internationalization**: Text MUST be externalized from components
  so translation does not require code changes; layouts MUST tolerate text expansion.
- **Technology stack**: TODO(PROJECT_STACK): The repository does not yet define its
  language, framework, or hosting platform. Stack-specific constraints MUST be added
  when the stack is selected.

## Development Workflow & Quality Gates

- Work MUST follow the Spec Kit flow: specify → plan → tasks → implement. A change
  without an approved specification and plan MUST NOT enter implementation.
- Every pull request MUST pass, in CI and before merge: lint, format check, type check,
  unit and integration tests, contract tests where applicable, and the build.
- At least one reviewer MUST approve a pull request, and the author MUST NOT self-approve
  a consequential change.
- Reviewers MUST verify compliance with this constitution and MUST block changes that
  violate a NON-NEGOTIABLE principle.
- A change is "done" only when: behavior is specified, tests exist and pass, UX states
  and accessibility are verified, performance budgets are met, and documentation is
  updated.
- Any complexity beyond the simplest viable design MUST be justified in the plan and
  approved in review.
- Release notes MUST record user-visible changes, migrations, and any accepted deviation
  from a principle.

## Governance

- This constitution supersedes conflicting local conventions and ad-hoc practices.
  Where a conflict exists, the constitution wins.
- Amendments MUST be proposed as a documented change with rationale, reviewed by at
  least one maintainer, and merged only after approval. The amendment MUST update the
  version line and the Sync Impact Report.
- Versioning follows semantic versioning: MAJOR for backward-incompatible removals or
  redefinitions of principles, MINOR for new principles or materially expanded guidance,
  PATCH for clarifications and non-semantic fixes.
- Compliance MUST be verified in every pull request review. Maintainers SHOULD perform a
  periodic constitution audit and record findings.
- Deviations MUST be explicit, time-bounded, and approved in review; undocumented
  deviations are violations.
- Runtime development guidance in project documentation MUST remain consistent with this
  constitution; conflicts MUST be resolved in favor of the constitution.

**Version**: 1.0.0 | **Ratified**: 2026-12-03 | **Last Amended**: 2026-12-03
