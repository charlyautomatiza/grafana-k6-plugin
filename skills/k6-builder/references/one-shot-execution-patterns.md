# One-Shot Execution Patterns

Use these patterns to avoid correction loops after artifact generation.

## Goals

- First runnable command should work without manual patching.
- Required runtime variables must be explicit in the command itself.
- Script should fail fast with clear missing-variable errors.

## Command Rules

1. Always provide required variables with explicit `-e` flags.
2. Prefer deterministic command shape:
   - Local: `k6 run -e BASE_URL=... <script>`
   - Cloud (all runtime families): `k6 cloud run -e BASE_URL=... <script>`
3. Make cloud commands runtime-family aware before execution:
   - Run preflight: `command -v k6` and `k6 version`.
   - Classify runtime family using semantic version:
     - `V0_53_TO_V1_5` for `>=0.53.0` and `<1.6.0`
     - `V1_6_PLUS_V1_X` for `>=1.6.0` and `<2.0.0`
     - `V2_0_PLUS` for `>=2.0.0`
   - If version is unknown or parse fails, stop and ask for exact version instead of emitting cloud command.
4. Route cloud options by evidence, not assumptions:
   - Do not append `--project-id` unless current CLI/runtime evidence confirms support.
   - Keep project routing in environment variables (`K6_CLOUD_PROJECT_ID`, `K6_CLOUD_STACK_ID`) when required.
   - Before any cloud command, require either `K6_CLOUD_TOKEN` or a verified interactive login session.
5. Keep one-shot determinism in first attempt:
   - Do not run `--help` discovery before first command attempt after successful preflight.
   - Use help discovery only after a real blocking CLI error.
6. Do not depend on implicit shell exports in one-shot hints.

## Script Rules

1. Validate required variables at startup.
2. Keep errors short and actionable (`<VAR> environment variable is required`).
3. Keep script portable across local/cloud modes.

## Traceability

1. Use `TRACE_MODE=basic` for concise troubleshooting logs.
2. Keep trace logs to one line for iteration start and one line for result.
3. Default trace mode should be `basic` for cloud execution hints unless the user explicitly opts out.
4. Keep local-only execution hints at `TRACE_MODE=off` unless the user explicitly opts in.
