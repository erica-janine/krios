"""Pure-code guardrail hooks.

Lanes and the untrusted-content scan live here. They record decisions. They
do not call a model, and retrieved text is never treated as instructions.
"""
