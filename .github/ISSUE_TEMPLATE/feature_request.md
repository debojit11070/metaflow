---
name: Feature Request
description: Suggest a new feature or enhancement
labels: [enhancement]
---

## Problem / Motivation

Describe the **problem** you're trying to solve, not the solution.

<!-- Example: "When writing large flows with many steps, it's hard to see which steps depend on which data. I spend time manually tracing artifacts and their usage."  -->

## Proposal

How should Metaflow address this? Be specific about:
- What the feature does
- How users would interact with it
- What problems it solves

## Example Usage

Show how you'd use this feature:

```python
from metaflow import FlowSpec, step

class MyFlow(FlowSpec):
    @step
    def start(self):
        # Example of using the new feature
        pass

if __name__ == '__main__':
    MyFlow()
```

## Affected Area

What part of Metaflow would this impact? Check all that apply:

- [ ] Flow definition / step execution
- [ ] Artifact storage / datastore
- [ ] Orchestration (AWS Step Functions / Kubernetes / etc.)
- [ ] Client API / flow inspection
- [ ] Logging / monitoring
- [ ] Extensions / plugin system
- [ ] Documentation
- [ ] Developer experience (CLI, configuration, etc.)

## Alternatives Considered

What else did you consider? Why is your proposal better?

## Additional Context

- Is this a blocker for your use case?
- Are there related issues or discussions?
- Any mockups, sketches, or references?
