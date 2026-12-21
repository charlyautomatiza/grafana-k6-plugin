# SLA Defaults & Threshold Recommendations

## Default SLA by Profile

| Profile | p95 Latency | p99 Latency | Error Rate | Check Success |
|---------|-------------|-------------|------------|---------------|
| minimal | <800ms | <1440ms | <2% | >95% |
| standard | <500ms | <900ms | <1% | >95% |
| aggressive | <300ms | <700ms | <0.5% | >99% |

## Environment to Profile Mapping

When no explicit profile is specified, the following environment-to-profile mapping is used:

| Environment | Default Profile | Rationale |
|-------------|----------------|-----------|
| `dev`, `local` | minimal | Lower expectations for local development environments |
| `staging`, `qa`, `test` | standard | Representative of production expectations |
| `prod`, `production` | standard | Recommended production baseline profile |

This mapping ensures consistent profile selection across different deployment contexts. Users can override by explicitly specifying a profile (e.g., `--profile=standard`).

## Dynamic Capacity Assessment Baseline

Load generator capacity must be calculated from the current execution context rather than from a universal VU table.

Required inputs:

- `logical_cpu`
- `free_ram_gb`
- `fd_limit`
- `ephemeral_port_budget`
- environment type (`local`, `ci`, `container`, `cloud`, or `distributed`)
- user-declared restrictions

Optional telemetry:

- prior stable VU count
- prior stable arrival rate
- observed CPU saturation
- observed memory per VU
- prior port exhaustion or socket-pressure signals

Required behavior:

1. Derive `capacity_estimate.vus_max` and `capacity_estimate.arrival_rate_max` from the current machine evidence.
2. Derive `safe_limit_recommendation` from the same estimate.
3. Derive `scale_out_recommendation.additional_nodes`, `additional_cpu_percent`, and `additional_ram_gb` whenever projected load exceeds the safe operating range.
4. If critical inputs are missing, use a conservative `[assumption-based]` estimate and state what evidence is missing.
5. Do not rely on a global fixed maximum such as a single laptop or CI runner VU ceiling.

Canonical alert when risk exists:

```md
LOAD GENERATOR CAPACITY ALERT
Risk Detected: The requested scenario ([X] VUs) exceeds the load generator operating limit ([Y] VUs).
Impact: Possible metric skew, TCP port exhaustion, or k6 process collapse.
Recommendation: Reduce the scenario to [Z] VUs or use distributed infrastructure with at least [N] additional nodes.
```

## Parsing Examples

### Input: `p95<400ms,p99<900ms,error<1%`
Output:
```javascript
{
  http_req_duration: ['p(95)<400', 'p(99)<900'],
  http_req_failed: ['rate<0.01'],
  checks: ['rate>0.95']
}
```

### Input: `p95<2s` (with inference)
Output:
```javascript
{
  http_req_duration: ['p(95)<2000', 'p(99)<3600'],  // p99 = p95 * 1.8
  http_req_failed: ['rate<0.01'],
  checks: ['rate>0.95']
}
```

### Input: `p95<500ms AND p99<900ms AND error<1%` (explicit AND)
Output:
```javascript
{
  http_req_duration: ['p(95)<500', 'p(99)<900'],
  http_req_failed: ['rate<0.01'],
  checks: ['rate>0.95']
}
```

### Input: `p95<300ms AND p95>50ms` (range constraint)
Output:
```javascript
{
  http_req_duration: ['p(95)<300', 'p(95)>50'],  // Multiple conditions on same metric
  http_req_failed: ['rate<0.01'],
  checks: ['rate>0.95']
}
```

> **IMPORTANT: Note on p99 Inference:** The `p99 = p95 * 1.8` formula is an empirical heuristic based on common latency distributions. This is not an official k6 standard and must not be treated as universally valid.
>
> Use this approximation only as an initial baseline when real p99 measurements are unavailable. Replace it with measured p99 values from representative environments (staging or production-like) before final SLA sign-off.

## Protocol-Specific Metrics

### HTTP
- `http_req_duration` - Total request time
- `http_req_waiting` - Time to first byte
- `http_req_connecting` - TCP connection time
- `http_req_failed` - Requests marked as failed by k6 according to expected status criteria (by default, responses outside 2xx/3xx) and network/transport errors

### gRPC
- `grpc_req_duration` - Total RPC time
- `grpc_rpc_failed` - Custom `Rate`, not a built-in metric. Use the profile's error limit, e.g. `grpc_rpc_failed: ['rate<0.01']` for error<1%.
- `grpc_req_failed` is not built in; it is valid only when explicitly declared and populated as a custom `Rate` with the same failure polarity.

Declare the Rate at init and add exactly one sample for each attempted RPC: `0` for `grpc.StatusOK`, `1` for a non-OK response or an exception from `client.invoke()`. Preserve the exception after recording it. Connection failures before invocation are outside this RPC rate and must be reported separately.

```javascript
import grpc from 'k6/grpc';
import { Rate } from 'k6/metrics';

const grpcRpcFailed = new Rate('grpc_rpc_failed');

export const options = {
  thresholds: {
    grpc_req_duration: ['p(99)<900'],
    grpc_rpc_failed: ['rate<0.01'],
  },
};

function invokeRpc(client, method, request, params) {
  let failed = true;
  try {
    const response = client.invoke(method, request, params);
    failed = !response || response.status !== grpc.StatusOK;
    return response;
  } finally {
    grpcRpcFailed.add(failed);
  }
}
```

### Browser
- `browser_web_vital_fcp` - First Contentful Paint
- `browser_web_vital_lcp` - Largest Contentful Paint
- `browser_web_vital_cls` - Cumulative Layout Shift
