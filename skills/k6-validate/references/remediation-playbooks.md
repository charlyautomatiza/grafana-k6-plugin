# k6-validate Remediation Playbooks

Copy-paste-ready templates for common validation findings.

## Playbook 1: Anonymous Default Function

**Problem**
- Anonymous default export reduces traceability and makes debugging harder.

**Before**
```javascript
import http from 'k6/http';

export default function() {
  http.get(`${__ENV.BASE_URL}/health`, { timeout: '30s' });
}
```

**After**
```javascript
import http from 'k6/http';

export default function runHttpSmoke() {
  http.get(`${__ENV.BASE_URL}/health`, { timeout: '30s' });
}
```

## Playbook 2: Missing Sleep Between Iterations

**Problem**
- Tight loops can create unrealistic load and noisy latency.

**Before**
```javascript
import http from 'k6/http';

export default function runHttpLoad() {
  http.get(`${__ENV.BASE_URL}/catalog`, { timeout: '30s' });
}
```

**After**
```javascript
import http from 'k6/http';
import { sleep } from 'k6';

export default function runHttpLoad() {
  http.get(`${__ENV.BASE_URL}/catalog`, { timeout: '30s' });
  sleep(1);
}
```

## Playbook 3: Hard-Coded URL

**Problem**
- Hard-coded targets reduce portability and can hit production unintentionally.

**Before**
```javascript
const BASE_URL = 'https://api.prod.example.com';
```

**After**
```javascript
const BASE_URL = __ENV.BASE_URL;

if (!BASE_URL) {
  throw new Error('BASE_URL environment variable is required');
}
```

## Playbook 4: Missing Checks

**Problem**
- Without checks, the test cannot assert functional correctness.

**Before**
```javascript
import http from 'k6/http';

export default function runHttpLoad() {
  http.get(`${__ENV.BASE_URL}/users`, { timeout: '30s' });
}
```

**After**
```javascript
import http from 'k6/http';
import { check } from 'k6';

export default function runHttpLoad() {
  const res = http.get(`${__ENV.BASE_URL}/users`, { timeout: '30s' });
  check(res, {
    'status is 200': (r) => r.status === 200,
    'response time < 500ms': (r) => r.timings.duration < 500,
  });
}
```

## Playbook 5: Missing Timeout

**Problem**
- Requests without explicit timeout may not align with SLA expectations.

**Before**
```javascript
http.get(`${__ENV.BASE_URL}/users`);
```

**After**
```javascript
http.get(`${__ENV.BASE_URL}/users`, { timeout: '30s' });
```

## Playbook 6: Browser Lifecycle Leak (Missing Close on Some Paths)

**Problem**
- Closing `page` only in one branch can leak resources in browser scenarios.

**Before**
```javascript
import { browser } from 'k6/browser';

export default async function runBrowserFlow() {
  const context = await browser.newContext();
  const page = await context.newPage();

  try {
    await page.goto(__ENV.BASE_URL);
    await page.click('[data-testid="checkout"]');
  } catch (err) {
    await page.close();
  }
}
```

**After**
```javascript
import { browser } from 'k6/browser';

export default async function runBrowserFlow() {
  const context = await browser.newContext();
  const page = await context.newPage();

  try {
    await page.goto(__ENV.BASE_URL);
    await page.click('[data-testid="checkout"]');
  } finally {
    await page.close();
    await context.close();
  }
}
```

## Playbook 7: gRPC Reconnect Per Iteration

**Problem**
- Reconnecting per iteration creates avoidable overhead and unstable latency.

**Before**
```javascript
import grpc from 'k6/grpc';

export default function runGrpcLoad() {
  const client = new grpc.Client();
  client.load(['definitions'], 'service.proto');
  client.connect(__ENV.GRPC_ADDR, { plaintext: false });
  client.invoke('service.Method', { id: '1' });
  client.close();
}
```

**After**
```javascript
import grpc from 'k6/grpc';

const client = new grpc.Client();
client.load(['definitions'], 'service.proto');

export default function runGrpcLoad() {
  client.connect(__ENV.GRPC_ADDR, { plaintext: false, timeout: '10s' });
  client.invoke(
    'service.Method',
    { id: '1' },
    { metadata: { authorization: `Bearer ${__ENV.GRPC_TOKEN}` }, timeout: '5s' }
  );
}

export function teardown() {
  client.close();
}
```

## Playbook 8: Missing Host Audit for >500 VUs

**Problem**
- Scenarios above 500 VUs were generated without pre-generation host audit evidence.

**Before**
```md
Projected load: 1200 VUs
machine_profile: [assumption-based]
```

**After**
```bash
node skills/k6-validate/scripts/audit-host.js
# fallback
python3 skills/k6-validate/scripts/audit-host.py
```

Use resulting JSON to populate `machine_profile`, recompute `capacity_estimate`, and regenerate risk classification.

## Playbook 9: Coordinated Omission Risk Under Runtime Stress

**Problem**
- Tail latency and timeout bursts suggest runtime overload; agent-time capacity audit alone may mask true user impact.

**Before**
```md
Status: PASS
Notes: Capacity gate completed pre-generation.
```

**After**
```md
Status: WARN
Notes:
- Potential coordinated omission detected (p99/p99.9 drift + timeout bursts).
- Agent-time host audit is valid, but runtime stress may still bias latency interpretation.
- Re-run with explicit timeout checks and compare sustained-rate histograms.
```

## Playbook 10: v2 Cloud Option on v1 Runtime

**Problem**
- Script uses v2 cloud behavior while runtime family is below v2.0.0.

**Before**
```javascript
export const options = {
  cloud: {
    projectID: 42,
    drop_metrics: ['http_req_connecting'],
  },
};
```

**After**
```javascript
// v1-safe cloud options (example)
export const options = {
  cloud: {
    stackID: Number(__ENV.K6_CLOUD_STACK_ID),
  },
};
```

## Playbook 11: Invalid Cloud Distribution Percent Total

**Problem**
- `options.cloud.distribution` total percent is not exactly 100.

**Before**
```javascript
export const options = {
  cloud: {
    distribution: {
      east: { loadZone: 'amazon:us:ashburn', percent: 60 },
      west: { loadZone: 'amazon:us:portland', percent: 30 },
    },
  },
};
```

**After**
```javascript
export const options = {
  cloud: {
    distribution: {
      east: { loadZone: 'amazon:us:ashburn', percent: 60 },
      west: { loadZone: 'amazon:us:portland', percent: 40 },
    },
  },
};
```

## Playbook 12: Hard-Coded Cloud Token

**Problem**
- `K6_CLOUD_TOKEN` value is embedded in code.

**Before**
```javascript
const K6_CLOUD_TOKEN = 'tok_live_abc123';
```

**After**
```javascript
const K6_CLOUD_TOKEN = __ENV.K6_CLOUD_TOKEN;

if (!K6_CLOUD_TOKEN) {
  throw new Error('K6_CLOUD_TOKEN environment variable is required');
}
```
