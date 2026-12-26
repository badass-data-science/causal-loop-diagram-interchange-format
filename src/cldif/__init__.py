"""CLDIF reference validator: the Causal Loop Diagram Interchange Format.

    >>> from cldif import validate
    >>> result = validate("model.cldif.json")
    >>> result.valid, result.errors, result.warnings

The specification is in docs/spec/cldif-0.1.md of the source repository, and
the 0.2 working draft, which adds view documents, in docs/spec/cldif-0.2.md.
"""

from .findings import Finding
from .validate import Result, derive_polarity, flatten, model_hash, validate

__version__ = "0.2.0rc1"

__all__ = [
    "Finding",
    "Result",
    "__version__",
    "derive_polarity",
    "flatten",
    "model_hash",
    "validate",
]
