# Docstring Style Guide

The project uses **Google style docstrings** for all public Python functions, classes, and methods. The style is enforced by the `ruff` linter (rule `D` for docstrings) and the `pydocstyle` configuration in `pyproject.toml`.

Key points:
- A one‑line summary ending with a period.
- Blank line, then a description section (optional).
- Sections for `Args`, `Returns`, `Raises`, and `Examples` using the Google headings.
- No type information in the docstring; type hints are expressed in function signatures.

Example:
```python
def add(a: int, b: int) -> int:
    """Add two integers.

    Args:
        a: First integer.
        b: Second integer.

    Returns:
        The sum of ``a`` and ``b``.
    """
    return a + b
```

Refer to the official guide for details: https://google.github.io/styleguide/pyguide.html#383-functions-and-methods
