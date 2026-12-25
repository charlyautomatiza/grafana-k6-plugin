# k6 Threshold Validation Rules

## Threshold Categories by Metric

### Response Time (Latency)
- **Metric:** `http_req_duration`, `grpc_req_duration`, `browser_web_vital_*`
- **Typical ranges:**
  - Aggressive SLA: p95 < 300ms
  - Standard SLA: p95 < 500ms
  - Lenient SLA: p95 < 1000ms
- **Validation rule:** p95 should be ≤ p99 and ≥ p50

| Profile | p50 (median) | p95 | p99 | p99.9 |
|---------|-----------|---|---|-------|
| Web API | 80ms | 200ms | 400ms | 800ms |
| Mobile API | 150ms | 400ms | 900ms | 1500ms |
| Browser | 200ms | 600ms | 1200ms | 3000ms |
| gRPC | 50ms | 150ms | 300ms | 600ms |

### Error Rates
- **Metric:** `http_req_failed` for HTTP; an explicitly declared and populated custom `Rate` for gRPC (default name `grpc_rpc_failed`).
- gRPC has no built-in `grpc_req_failed`. An undeclared `grpc_req_failed` threshold is an **ERROR**; recommend declaring and populating a custom Rate or replacing the threshold with a properly declared and populated one. Do not reject a valid custom Rate solely because it is named `grpc_req_failed`.
- Verify that the Rate records exactly one sample per attempted `client.invoke()`: `0` for `grpc.StatusOK`, `1` for non-OK responses or thrown invocations. Flag missing samples, inverted polarity, or thresholds inconsistent with the stated SLA. Connection failures before invocation are outside the RPC rate and must be reported separately.
- **Typical ranges:**
  - Aggressive SLA: error rate < 0.5% (0.005)
  - Standard SLA: error rate < 1% (0.01)
  - Acceptable SLA: error rate < 5% (0.05)
- **Validation rule:** Error threshold should never be > 10% for load tests

### Checks Pass Rate (Success Rate)
- **Metric:** `checks`
- **Typical ranges:**
  - Aggressive SLA: > 99% (0.99)
  - Standard SLA: > 97% (0.97)
  - Minimum acceptable: > 95% (0.95)
- **Validation rule:** Should correlate with error rate (inverse relationship)
- **Terminology rule:** Use **Checks Pass Rate** as canonical term. Treat "success rate" as synonym only when explicitly mapped to `checks`.

## Metric Observation Coverage

A threshold result without observations does not prove its SLO, even if reported as passing. Check each threshold against its exact metric and complete tag selector:

- In script-only review, trace producers through the provided entry points, scenario `exec` functions, helpers, imports, and applicable lifecycle functions. A `checks` threshold needs a reachable `check()` producer; a custom metric threshold needs a reachable sample-producing call such as `.add()`, with matching tags for a scoped threshold.
- If the provided artifacts establish that no corresponding producer or matching reachable sample-producing path exists, emit a `WARNING` identifying the threshold and evidence, and recommend adding or connecting a producer with matching tags. This is a static coverage gap, not proof of a runtime sample count. A reachable producer alone does not prove observations occurred.
- If code, imports, execution paths, or tag values are incomplete or dynamic and absence cannot be established, label coverage `unknown`; request the missing artifacts or runtime evidence rather than claiming zero samples or a proven gap.
- For supplied runtime evidence, match the same run and exact metric and tag scope. An explicit zero observation count (for checks, zero passes plus zero failures) means `unverified/no data`, not an SLO pass, even when the threshold result says pass. Emit a `WARNING` and recommend exercising the producer and collecting scoped counts. Observations in an aggregate or another tag subset do not establish observations in this scope.
- A known positive count removes the no-data concern for that scope; assess the actual threshold result separately. A measured value of zero, including a zero rate or counter sum, is not itself a zero sample count. Missing, ambiguous, or mismatched counts are `unknown`, not zero or proof of a pass; request scoped counts for the same run.
- Report these findings within the existing validation report sections and severity model. Do not equate script validation or a threshold's configured shape with a verified runtime SLO.

## Threshold Consistency Checks

### Check 1: Latency Ordering
```python
# p95 <= p99 <= p99.9
If p95_threshold > p99_threshold:
  Severity: ERROR
  Message: "p95 latency cannot exceed p99"
```

### Check 2: Error Rate Realism
```python
# If error_rate_threshold > 5%, flag as lenient
If error_rate_threshold > 0.05:
  Severity: WARNING
  Message: "Error rate threshold is over 5%; consider tightening for production"
```

### Check 3: Threshold Alignment with Scenario Type
```
Scenario: stress test
Expected error threshold: Higher (e.g., < 2–5%)
Actual: < 0.1%
Severity: WARNING
Message: "Stress test threshold may be too strict; consider p95<1000ms, error<5%"
```

### Check 4: Implicit Success Metrics
```python
# If checks exist but a protocol-appropriate error threshold is missing
If HTTP is exercised and "checks" in thresholds and "http_req_failed" not in thresholds:
  Severity: WARNING
  Message: "Checks defined but no error rate threshold; consider adding error rate check"
If gRPC is exercised and "checks" in thresholds and no valid custom RPC error Rate threshold exists:
  Severity: WARNING
  Message: "Checks defined but no gRPC error rate threshold; declare and populate a custom Rate"
```

### Check 5: Cloud Distribution Schema and Math
```python
# When options.cloud.distribution is declared
If any entry is missing loadZone or percent:
  Severity: ERROR
  Message: "Cloud distribution entries must include loadZone and percent"

If any percent is not an integer:
  Severity: ERROR
  Message: "Cloud distribution percent values must be integers"

If sum(percent_values) != 100:
  Severity: ERROR
  Message: "Cloud distribution percent total must equal 100"
```

### Check 6: Cloud Option Allowlist for Version Family
```python
# Validate options.cloud keys against runtime family
If runtime_family in [V0_53_TO_V1_5, V1_6_PLUS_V1_X] and v2_only_cloud_option_detected:
  Severity: ERROR
  Message: "Cloud option is not allowed for this runtime family"
```
## Example Validations

### Valid ✅
```javascript
thresholds: {
  http_req_duration: ['p(95)<500', 'p(99)<1000'],
  http_req_failed: ['rate<0.01'],
  checks: ['rate>0.95'],
}
```

### Invalid ❌ (p95 > p99)
```javascript
thresholds: {
  http_req_duration: ['p(95)<1000', 'p(99)<500'],  // ERROR: ordering
}
```

### Invalid ❌ (missing error threshold)
```javascript
thresholds: {
  http_req_duration: ['p(95)<500'],  // WARNING: no error rate
}
```

### Invalid ❌ (thresholds too lenient for load test)
```javascript
thresholds: {
  http_req_duration: ['p(95)<3000'],  // WARNING: unusually high for load test
  http_req_failed: ['rate<0.1'],      // WARNING: 10% error rate
}
```

## Threshold Derivation Rules

Cross-skill coherence rule:

- If thresholds are explicitly derived from approved `k6-plan`/`k6-config` defaults and assumptions are documented, do not raise warning solely because scenario-specific defaults differ.
- Raise warning only when thresholds are missing, internally inconsistent, or clearly misaligned with stated SLA.

When user doesn't specify thresholds, apply these defaults:

The following examples are HTTP defaults. For gRPC, retain the corresponding latency and error limits but use native `grpc_req_duration` and a declared and populated custom `grpc_rpc_failed` Rate; do not use HTTP metrics for RPCs.

### For "load" scenario
```javascript
thresholds: {
  http_req_duration: ['p(95)<500', 'p(99)<900'],
  http_req_failed: ['rate<0.01'],
  checks: ['rate>0.95'],
}
```

### For "stress" scenario
```javascript
thresholds: {
  http_req_duration: ['p(95)<800', 'p(99)<1440'],  // relaxed
  http_req_failed: ['rate<0.05'],                   // more lenient
  checks: ['rate>0.90'],
}
```

### For "spike" scenario
```javascript
thresholds: {
  http_req_duration: ['p(95)<1000', 'p(99)<2000'],  // very relaxed
  http_req_failed: ['rate<0.10'],                    // less critical
  checks: ['rate>0.85'],
}
```

### For "soak" scenario
```javascript
thresholds: {
  http_req_duration: ['p(95)<500', 'p(99)<900'],   // same as load
  http_req_failed: ['rate<0.01'],                   // strict (long duration)
  checks: ['rate>0.95'],
}
```

### For "smoke" scenario
```javascript
thresholds: {
  http_req_duration: ['p(95)<800'],                 // generous (quick test)
  http_req_failed: ['rate<0.01'],
  checks: ['rate>0.95'],
}
```
