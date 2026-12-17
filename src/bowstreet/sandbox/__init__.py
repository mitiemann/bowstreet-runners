"""Process confinement, via sandlock.

Subprocesses launched through this package run under Landlock/seccomp; the
sandbox supervisor — not the agent — is the authoritative source of what was
allowed and what was denied.
"""
