"""Errors from a retrieval adapter. Messages do not include credentials."""


class RetrievalError(RuntimeError):
    """A search could not be built or the fixture or API reply was unusable."""
