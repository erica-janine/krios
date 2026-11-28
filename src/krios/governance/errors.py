"""Errors raised when a governance rule refuses an operation."""


class GovernanceError(ValueError):
    """A governance rule refused the operation. The store is unchanged unless stated."""
