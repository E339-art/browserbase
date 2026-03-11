# Contributing to browserbase

Thank you for taking the time to contribute! Here's how to get started.

## Development Setup

```bash
git clone https://github.com/E339-art/browserbase
cd browserbase
pip install -e ".[dev]"
playwright install chromium
```

## Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=browserbase --cov-report=term-missing

# Run a specific test file
pytest tests/test_extract.py -v
```

## Code Style

This project uses [black](https://black.readthedocs.io/) for formatting and [ruff](https://docs.astral.sh/ruff/) for linting.

```bash
# Format code
black browserbase/ tests/

# Check linting
ruff check browserbase/ tests/

# Type check
mypy browserbase/
```

## Submitting Changes

1. **Fork** the repository and create your branch from `main`.
2. **Write tests** for any new functionality.
3. **Ensure** all tests pass: `pytest`
4. **Format** your code: `black browserbase/ tests/`
5. **Open a pull request** with a clear description of your changes.

## Reporting Bugs

Please open an [issue](https://github.com/E339-art/browserbase/issues) with:
- A minimal reproducible example
- Your Python version (`python --version`)
- Your OS
- The full traceback

## Feature Requests

Open an [issue](https://github.com/E339-art/browserbase/issues) describing:
- The use case you're trying to solve
- What the API would look like

## Code of Conduct

Be kind. Treat contributors with respect. Harassment of any kind is not tolerated.
