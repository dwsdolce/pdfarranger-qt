import sys

# Absolute, not `from .app import main`. PyInstaller uses this file as the entry
# script and runs it as a top-level module with no package context, so a
# relative import fails at startup with "attempted relative import with no known
# parent package". The absolute form works both frozen and under
# `python -m sheaf`.
from sheaf import _release_guard

# Before Qt is imported, so a stale version or un-rolled release notes stop a
# checkout with a plain message rather than a half-started window. A frozen
# build is never stopped.
_release_guard.enforce()

from sheaf.app import main  # noqa: E402 - after the guard, on purpose

sys.exit(main())
