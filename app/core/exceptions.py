"""Application-specific domain exceptions for the Cross-Stitch Catalog API."""

class CrossStitchException(Exception):
    """Base exception for all application-specific domain errors."""

class ResourceNotFoundError(CrossStitchException):
    """Raised when a Pattern or Floss entry does not exist."""

class DataConflictError(CrossStitchException):
    """Raised when a unique constraint fails (e.g., duplicate pattern or DMC code)."""

class BusinessRuleError(CrossStitchException):
    """Raised when a domain business rule is violated."""
