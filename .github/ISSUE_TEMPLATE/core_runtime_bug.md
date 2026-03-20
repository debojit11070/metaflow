---
name: Core Runtime Bug
description: Report a bug in the Metaflow core runtime (datastore, orchestrators, execution engine)
labels: [bug, core-runtime]
---

## ⚠️ Core Runtime Issue

This template is for bugs affecting Metaflow's **core runtime**, **datastore**, **orchestrators**, or **execution engine**. These issues require higher-bar analysis including root cause and failure modes.

## Environment
- OS: <!-- Windows / macOS / Linux -->
- Python version: <!-- e.g., 3.8, 3.9, 3.10 -->
- Metaflow version: <!-- e.g., 2.19.0, or 'main' if from source -->
- Orchestrator: <!-- local / AWS Step Functions / Kubernetes / Argo Workflows -->
- Datastore: <!-- local / S3 / custom -->

## Root Cause Analysis

What do you think is the root cause? (Even if speculative, this helps focus debugging)

<!-- Describe your hypothesis -->

## Minimal Reproduction

Self-contained flow that reproduces the issue:

```python
from metaflow import FlowSpec, step

class MyFlow(FlowSpec):
    @step
    def start(self):
        # Minimal code to reproduce the bug
        pass

if __name__ == '__main__':
    MyFlow()
```

## Steps to Reproduce

1. <!-- Step 1 -->
2. <!-- Step 2 -->
3. <!-- Step 3 -->

## Expected Behavior

<!-- What should happen -->

## Actual Behavior

<!-- What actually happens -->

## Failure Modes

How does this bug affect workflows? Check all that apply:

- [ ] Breaks task execution
- [ ] Corrupts artifacts/datastore
- [ ] Race condition / intermittent failure
- [ ] Memory leak / resource exhaustion
- [ ] Silent data loss or incorrect results
- [ ] Orchestrator communication failure

## Full Error Output & Logs

```
<!-- Paste complete error traceback and any relevant logs -->
```

## Additional Context

- Metaflow logs: <!-- Enable with --log-level DEBUG -->
- Orchestrator logs: <!-- CloudWatch / kubectl logs / etc. -->
- Flow configuration: <!-- metaflow/metaflow_config.py settings, if custom -->
