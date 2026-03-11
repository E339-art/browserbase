---
name: Bug report
about: Report a bug in browserbase
title: "[Bug] "
labels: bug
assignees: ''
---

## Describe the bug

A clear and concise description of what the bug is.

## Minimal Reproducible Example

```python
from browserbase import Browser

with Browser() as browser:
    page = browser.open("https://example.com")
    # show what fails
```

## Expected behavior

What you expected to happen.

## Actual behavior

What actually happened. Include the full traceback.

```
Traceback (most recent call last):
  ...
```

## Environment

- **browserbase version**: (e.g. 0.1.0)
- **Python version**: (e.g. 3.11.4)
- **OS**: (e.g. macOS 14.2, Ubuntu 22.04, Windows 11)
- **Playwright version**: (run `pip show playwright`)
