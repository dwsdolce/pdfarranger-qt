# Copyright (C) 2026 Sheaf contributors
#
# pdfarranger is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation; either version 3 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License along
# with this program; if not, write to the Free Software Foundation, Inc.,
# 51 Franklin Street, Fifth Floor, Boston, MA 02110-1301 USA.

"""Refuse to run or build against a stale release identity.

The rule this enforces: **any development after a release must roll the
version number AND roll the release notes.** Until both are done, the tree
claims to be a release that has already shipped, so anything it produces -- a
window title, the About box, a bug report, an installer -- is mislabelled. So
this fires at the first moment that becomes true, not at packaging time.

Two conditions, both checked and reported together so one pass fixes both:

1. STALE VERSION -- ``__version__`` names a release that is already tagged in
   git, and HEAD has moved past that tag.
2. NOTES NOT ROLLED OVER -- the newest tag has no frozen ``## Version <tag> ``
   section in docs/ReleaseNotes.md, so the top section with the placeholders
   still holds that shipped release's notes.

Both clear the moment the version is bumped and the notes rolled, and neither
can be true again until the next release is tagged, so this gates the start of
each release cycle once, not every build. At a tagged commit itself nothing
fires: rebuilding or re-notarising the release just cut is legitimate.

**Development checkouts only.** A built application has no repository, and
its version is right by construction, so anything that cannot be evaluated --
a frozen bundle, no git, no tags -- is allowed. A released application must
never refuse to start over this.

Used two ways, one implementation:

- imported by ``__main__``, so ``python -m sheaf`` stops before Qt loads;
- run as a script by every build script and by CI --
  ``python sheaf/_release_guard.py`` -- which is why it is stdlib only and
  reads the version as text rather than importing the package.
"""

import os
import re
import subprocess
import sys

NOTES_PATH = os.path.join("docs", "ReleaseNotes.md")
INIT_PATH = os.path.join("sheaf", "__init__.py")


def _repo_root() -> str:
    """This file is ``<root>/sheaf/_release_guard.py``."""
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _git(root: str, *args: str):
    """Stripped stdout of a git command in ``root``, or None on any failure."""
    try:
        result = subprocess.run(["git", "-C", root, *args],
                                capture_output=True, text=True, timeout=5)
    except (OSError, subprocess.SubprocessError):
        return None
    if result.returncode != 0:
        return None
    return result.stdout.strip() or None


def _read_version(root: str):
    """``__version__`` from the package, read as text, or None."""
    try:
        with open(os.path.join(root, INIT_PATH), encoding="utf-8") as handle:
            found = re.search(r'^__version__ = "([^"]+)"', handle.read(), re.M)
    except OSError:
        return None
    return found.group(1) if found else None


def _check_version_fresh(root: str, version: str):
    """Fail when ``version`` is already tagged and HEAD has moved past it."""
    # Not tagged yet: the normal state once the version has been bumped.
    if _git(root, "rev-parse", "-q", "--verify", f"refs/tags/{version}") is None:
        return None
    ahead = _git(root, "rev-list", "--count", f"{version}..HEAD")
    if ahead is None or ahead == "0":
        # HEAD is the tagged commit: a rebuild of that release.
        return None
    return (
        f"STALE VERSION NUMBER\n"
        f"\n"
        f"  {INIT_PATH} says {version}, which is already released\n"
        f"  (git tag '{version}' exists), but HEAD is {ahead} commit(s) newer.\n"
        f"\n"
        f"  This code would be labelled as the released {version} everywhere\n"
        f"  it appears: About box, installer, bug reports.\n"
        f"\n"
        f"  FIX: bump __version__ in {INIT_PATH} and the version in\n"
        f"       pyproject.toml to the next release. Tag it only at release.")


def _check_notes_rolled(root: str):
    """Fail when the newest tag has no frozen section in the release notes."""
    latest = _git(root, "describe", "--tags", "--abbrev=0")
    if latest is None:
        return None  # nothing released yet, so nothing to freeze
    # Same trigger as the version check, so the pair fires together on the
    # first commit after a release and not on the tagged commit itself.
    ahead = _git(root, "rev-list", "--count", f"{latest}..HEAD")
    if ahead is None or ahead == "0":
        return None
    try:
        with open(os.path.join(root, NOTES_PATH), encoding="utf-8") as handle:
            content = handle.read()
    except OSError:
        return (
            f"RELEASE NOTES MISSING\n"
            f"\n"
            f"  {NOTES_PATH} could not be read, so the roll-over after\n"
            f"  {latest} cannot be verified.")
    # A frozen section reads "## Version <tag> · Build <n>"; the trailing
    # space keeps 0.1.2 from matching 0.1.20.
    if f"\n## Version {latest} " in f"\n{content}":
        return None
    return (
        f"RELEASE NOTES NOT ROLLED OVER after {latest}\n"
        f"\n"
        f"  {NOTES_PATH} has no frozen '## Version {latest}' section, so its\n"
        f"  top section still holds {latest}'s own notes, already shipped.\n"
        f"\n"
        f"  FIX:\n"
        f"    1. Freeze the top section: replace {{{{version}}}} and {{{{build}}}}\n"
        f"       with what {latest} shipped as, giving\n"
        f"       '## Version {latest} · Build <n>'.\n"
        f"    2. Add a new top section with the placeholders, and\n"
        f"       'What's New Since {latest}'.")


def failures() -> list:
    """Every unmet condition; empty means good to go.

    Empty, too, for anything that cannot be evaluated: a frozen bundle, a tree
    that is not a git work tree, or one with no tags.
    """
    if getattr(sys, "frozen", False):
        return []
    root = _repo_root()
    # Ask git rather than look for a .git directory: in a worktree .git is a
    # file, and a worktree is a checkout this must still cover.
    if _git(root, "rev-parse", "--git-dir") is None:
        return []
    # Only this source checkout, not a copy of the package that happens to sit
    # inside some unrelated repository.
    if not os.path.isfile(os.path.join(root, NOTES_PATH)):
        return []
    version = _read_version(root)
    if version is None:
        return [f"{INIT_PATH} has no __version__."]
    found = [_check_version_fresh(root, version), _check_notes_rolled(root)]
    return [f for f in found if f]


def enforce() -> None:
    """Print every unmet condition and exit non-zero, or return if all are met."""
    found = failures()
    if not found:
        return
    bar = "=" * 70
    print(bar, file=sys.stderr)
    print("BLOCKED: this tree is not ready for development after a release.",
          file=sys.stderr)
    for message in found:
        print("", file=sys.stderr)
        print(message, file=sys.stderr)
    print(bar, file=sys.stderr)
    sys.exit(1)


if __name__ == "__main__":
    enforce()
