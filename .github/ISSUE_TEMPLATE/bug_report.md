---
name: Bug Report
description: Report a bug in Metaflow
labels: [bug]
---

## Environment
- OS: <!-- Windows / macOS / Linux -->
- Python version: <!-- e.g., 3.8, 3.9, 3.10 -->
- Metaflow version: <!-- e.g., 2.19.0, or 'main' if from source -->
- Orchestrator: <!-- local / AWS Step Functions / Kubernetes / Argo Workflows -->

## Minimal Reproduction

Please provide a minimal, self-contained flow that reproduces the issue:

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

## Full Error Output

```
<!-- Paste the complete error traceback -->
```

## Additional Context

<!-- Any other context, screenshots, config files, etc. -->
