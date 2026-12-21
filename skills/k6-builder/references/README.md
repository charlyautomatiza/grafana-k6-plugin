# k6-builder References

Complete local reference set for runnable artifact generation.

## Local Reference Files

- **[executor-decision-matrix.md](executor-decision-matrix.md)** - Executor trade-offs, mapping, and capacity guardrails
- **[load-profiles.md](load-profiles.md)** - Standard VU and duration profiles (minimal, standard, aggressive)
- **[sla-defaults.md](sla-defaults.md)** - SLA defaults, parsing rules, and environment scaling boundaries
- **[data-integration.md](data-integration.md)** - CSV/JSON/environment variable data source patterns
- **[protocol-guide.md](protocol-guide.md)** - HTTP, gRPC, and browser generation patterns and examples
- **[one-shot-execution-patterns.md](one-shot-execution-patterns.md)** - Deterministic first-run command patterns
- **[certainty-and-evidence-policy.md](certainty-and-evidence-policy.md)** - Verified-facts-only reporting rules
- **[compact-output-contract.md](compact-output-contract.md)** - Compact response structure and token-cost controls

## Builder Focus

Use these references to support:
- executor selection translated into runnable options
- profile and SLA defaults translated into thresholds
- protocol-specific runnable script scaffolding
- multi-environment scaling and safe env-variable patterns
- cloud mode selection (`cloud-run`, `cloud-streaming-local-execution`, `local-only`)
- runtime-family gate across `V0_53_TO_V1_5`, `V1_6_PLUS_V1_X`, and `V2_0_PLUS`
- one-shot execution hints with explicit `-e` runtime variables
- compact output with verified-facts-only summaries

## Cloud Compatibility Vocabulary (Canonical)

Use this exact runtime family taxonomy across plan, builder, and validate:

- `V0_53_TO_V1_5`
- `V1_6_PLUS_V1_X`
- `V2_0_PLUS`

Verified cloud env keys:

- `K6_CLOUD_TOKEN`
- `K6_CLOUD_STACK_ID`
- `K6_CLOUD_PROJECT_ID`

## Safety Notes

- Never hard-code credentials in runnable artifacts.
- Prefer `__ENV` placeholders for secrets and base URLs.
- Emit `.env.example` placeholders only.

## Cloud v2 Command Matrix

Deterministic first-attempt mapping after preflight (`command -v k6` + `k6 version`):

- `V2_0_PLUS` -> `k6 cloud run <script>`
- `V1_6_PLUS_V1_X` -> `k6 cloud run <script>`
- `V0_53_TO_V1_5` -> `k6 cloud run <script>`

Guardrail:

- Do not use `--project-id` unless current CLI/runtime evidence explicitly supports it.
- Do not run `--help` before the first attempt; use help only after a real blocking command error.

## Project ID Decision Tree

When user requires `project_id` routing:

1. Resolve projects using `k6 cloud project list --json`.
2. Compare requested id with default routing.
3. If requested id equals default: use that route without rerouting; run only after explicit cost/quota opt-in.
4. If requested id differs from default and syntax is not verified: stop and request confirmation before any paid run.

## Anti-Rerun Cost Protocol

Use this protocol for cloud paid safety:

Before the first cost-bearing Cloud action in either `cloud-run` or `cloud-streaming-local-execution`, require explicit cost/quota opt-in. If absent, do not run: show the intended mode and target, cost/quota impact (`unknown` when unverified), and ask for confirmation. A runnable command, authentication, or routing acceptance is not consent.

1. Allow only one paid cloud run by default per task.
2. Any rerun requires explicit user confirmation and short reason.
3. Capture and persist first run identity (`run_url` and `run_id`).
4. If output is truncated, check status of the same run identity; do not relaunch automatically.
5. If run URL exists and status is `Running`, report monitoring guidance instead of rerun.
