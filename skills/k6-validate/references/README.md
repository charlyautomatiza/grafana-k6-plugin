# k6-validate References

Detailed validation criteria, severity models, and remediation playbooks for k6 script validation.

## Local Reference Files

- **[severity-and-antipatterns.md](severity-and-antipatterns.md)** — Error/warning/info classification and anti-pattern catalog
- **[threshold-validation-rules.md](threshold-validation-rules.md)** — Threshold range checks and consistency rules
- **[load-profile-validation-rules.md](load-profile-validation-rules.md)** — VU/duration/stages validation patterns
- **[goja-k6-compatibility-matrix.md](goja-k6-compatibility-matrix.md)** — JavaScript runtime compatibility, allowed/prohibited modules
- **[remediation-playbooks.md](remediation-playbooks.md)** — Copy-paste-ready before/after templates for common fixes
- **[certainty-and-compact-output.md](certainty-and-compact-output.md)** — Verified evidence reporting and compact output rules

## Core Topics

- Severity model (ERROR, WARNING, INFO) and when to report each
- Threshold validation patterns (missing, weak, inconsistent with SLA)
- Load profile validation patterns (missing `vus`/`duration`, malformed stages)
- Protocol-specific anti-patterns (HTTP, gRPC, browser)
- Remediation guidance with corrected examples
- Cloud version-family mismatch detection (v1.x vs v2.x behavior)
- Cloud distribution validation (`options.cloud.distribution` totals and schema)
- Cloud auth/routing safety checks (`K6_CLOUD_TOKEN`, `K6_CLOUD_STACK_ID`, `K6_CLOUD_PROJECT_ID`)
- certainty-only summary rules and compact report constraints

## Cloud Compatibility Vocabulary (Canonical)

Use this exact runtime family taxonomy across plan, builder, and validate:

- `V0_53_TO_V1_5`
- `V1_6_PLUS_V1_X`
- `V2_0_PLUS`

## Implementation Rules

1. **Missing thresholds = ERROR** — Test must have explicit success criteria
2. **Missing load profile = ERROR** — Must know VUs, duration, or iterations
3. **Protocol mismatches = WARNING** — e.g., gRPC without TLS, no auth headers
4. **Anti-patterns = WARNING or INFO** — Depends on security vs. style
5. **All findings include remediation code** — Users get concrete fixes, not just problems

## Validation Output Format

Each finding includes:
- **Description** — What problem was detected
- **Severity** — ERROR / WARNING / INFO
- **Location** — Line number(s) in script (or sanitized snippet)
- **Remediation** — Sanitized code example showing the fix (never reproduce literal secrets from input scripts; use `******` by default or `<REDACTED_SECRET>` when typed labeling is needed)
- **Why** — Brief explanation of the impact

## Output Contract Alignment

Validation output must stay deterministic and compact:

- Use Markdown artifact name: `validation-report.md`
- Keep section order aligned with `skills/k6-validate/SKILL.md`
- Use a compact findings table with columns: `#`, `Severity`, `Finding`, `Recommended Fix`
- Ensure every finding has severity + at least one actionable fix snippet in `Suggested Fixes`
- Group findings by severity badge in this order: 🔴, 🟡, ℹ️
- Add a fix priority matrix with estimated remediation time
- Redact credential values in all evidence and fix snippets; report secret type + location instead of literal values

## Scripted Validation Procedures

See [testing-guide.md](testing-guide.md) for:
- Unit-level validation patterns for `k6-validate`
- Manual regression test cases for common scenarios
- Troubleshooting guidance for validation edge cases
