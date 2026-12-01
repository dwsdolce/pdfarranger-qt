<p align="center">
  <img src="data/icons/sheaf.svg" width="120" alt="Sheaf icon">
</p>

<h1 align="center">Sheaf</h1>

<p align="center">
  <b>Read, review, fill in and rearrange PDFs — and save once.</b>
</p>

---

Sheaf opens one or more PDFs as a single working document. You can read it, mark it up
with comments, highlights, drawings and stamps, carry a discussion on each mark with
replies and a review status, fill in its forms, and rearrange its pages — then write the
result out once. Every change is made in memory with undo; nothing touches disk until you
save.

It began as a **PySide6/Qt port** of [PDF Arranger](https://github.com/pdfarranger/pdfarranger)
1.14, which is itself derived from PDF-Shuffler, and does everything PDF Arranger does:
merge, split, reorder, rotate, crop, overlay and impose pages. The PDF work is done by
[pikepdf](https://github.com/pikepdf/pikepdf); pages are drawn by Qt's own PDFium-based
`QtPdf`.

## Download

Installers for each release are on the
[Releases page](https://github.com/dwsdolce/sheaf/releases), with their SHA-256 checksums
in `SHA256SUMS`:

| Platform | File |
| --- | --- |
| macOS | `Sheaf_V<version>.dmg` — signed and notarised |
| Windows | `Sheaf_V<version>.exe` — an installer, not yet signed |
| Linux | `sheaf-<version>-x86_64.AppImage` — Ubuntu 22.04 and later, and distributions of that age |
| Debian, Ubuntu, Mint | `sheaf-<version>-x86_64.deb` |
| Fedora | `sheaf-<version>-x86_64.rpm` |

**Help ▸ Release Notes** in the application lists what each release added.

## Features

- **Read** — documents open in a continuous page view, one page at a time or two side by
  side. Select and copy text, follow links, jump to a page, and find text with case,
  whole-word and regular-expression options and a list of every match.
- **Review** — a tool strip of comments, text boxes and callouts, highlight, underline
  and strikethrough, proposed replacements and insertions, lines, shapes, clouds, freehand
  drawing, stamps of your own, and attached files. Every mark carries a note, replies and a
  review status, and the marks a document already had work the same way.
- **Fill in forms** — tick boxes and text fields, in the order the form declares, with
  undo. A signed document opens read-only rather than have its signature broken.
- **Bookmarks** — add, rename, re-nest by dragging and style the document's outline.
- **Arrange** — drag pages into order within a window or between windows, move them a
  long way at once, reverse a range, swap odd and even pages, and interleave two
  single-sided scans.
- **Pages** — rotate, crop, trim white borders, resize to any paper size, split a page
  into tiles, lay one page over another, build or take apart a folded booklet, put
  several pages on one sheet, and add page numbers or a watermark.
- **Save and export** — to one file or one per page, to PNG or JPEG, or to a rasterised
  PDF. Compress a document's images, optimise it for the web, repair a damaged file,
  remove its metadata, set how readers open it, or protect it with a password. Print.
- **Everywhere** — a native interface on Windows, macOS and Linux, light or dark, in 33
  languages that change without a restart, with every keyboard shortcut rebindable.

## Running from source

### 1. Prerequisites

- Install Python 3.14 or later from <https://www.python.org/>.
- Clone the repository:
  - `git clone https://github.com/dwsdolce/sheaf`
  - `cd sheaf`

### 2. System dependencies

None. Qt, pikepdf, img2pdf and Pillow all ship as wheels — there is no GTK, no
PyGObject, no poppler and no system package to install on any platform.

### 3. Create a virtual environment (recommended)

- `python3.14 -m venv .venv`
- Activate it:
  - Linux/macOS: `source .venv/bin/activate`
  - Windows (PowerShell): `.\.venv\Scripts\Activate.ps1`
  - Windows (Git Bash): `source .venv/Scripts/activate` (note `Scripts`, not `bin`)

### 4. Install the project

All dependencies are declared in [pyproject.toml](pyproject.toml).

- Run-only install: `pip install -e .`
- Developer install (adds pytest, ruff, Babel and PyInstaller): `pip install -e ".[dev]"`

The `dev` extra covers running the tests *and* building installers, and a build machine
needs it too: every build compiles the translation catalogues, which takes Babel.

### 5. Launch

- `python -m sheaf` — or `sheaf` once installed
- Optionally with files: `python -m sheaf one.pdf two.pdf`

## Testing

```bash
pytest tests
```

The suite drives a real Qt application under the **offscreen** platform, so it exercises
the render thread, the item model and the export path rather than mocking them. A couple
of colour-scheme assertions need a real windowing system and skip by default; run them
with:

```bash
QT_QPA_PLATFORM=windows pytest tests/test_theme.py
```

Modal message boxes are replaced with recorders during the run — under the offscreen
platform a single unexpected dialog would otherwise block the whole suite instead of
failing one test.

The test files mirror the package: `test_core.py`, `test_render.py`, `test_model.py`,
`test_view.py`, `test_export.py` and so on, plus `test_window.py` for the menu actions
and `test_packaging.py` for the project metadata. `tests/conftest.py` holds the
once-per-process setup — the offscreen platform, the single `QApplication`, the
message-box recorders — and `tests/support.py` the shared helpers and fixture paths.

## Building installers

One script per platform in [packaging/](packaging/). Each does the same five things —
compile the translation catalogues, render the icons from their SVGs, stamp the build
number from git, run PyInstaller, then wrap the result in the platform's installer format.

| Platform | Command | Produces |
| --- | --- | --- |
| Windows | `packaging\build_win.bat` (cmd)<br>`packaging/build_win` (Cygwin, Git Bash) | `installer/Sheaf_V<version>.exe` |
| macOS | `packaging/build_mac [dmg\|pkg]` | `Sheaf_V<version>.dmg` |
| Linux | `packaging/build_linux [app\|appimage\|deb\|rpm]` | `dist/sheaf-<version>-<arch>.{AppImage,deb,rpm}` |

All three need `pip install -e ".[dev]"` first. Each also needs one native tool that is
not a Python package:

- **Windows** — [Inno Setup 6](https://jrsoftware.org/isdl.php), expected at
  `C:\Program Files (x86)\Inno Setup 6\ISCC.exe`
- **macOS** — `create-dmg` (`brew install create-dmg`); `.icns` generation uses `sips`
  and `iconutil`, which ship with the system
- **Linux** — one per format: [appimagetool](https://github.com/AppImage/AppImageKit/releases)
  for the AppImage, at `~/bin/appimagetool` or wherever `APPIMAGETOOL` points; `dpkg-deb`
  and `dpkg-shlibdeps` (the `dpkg` package) for the `.deb`; `rpmbuild` (`rpm` on Debian and
  Ubuntu, `rpm-build` on Fedora) for the `.rpm`

### Linux packages

`packaging/build_linux` builds all three formats by default. Name the ones you want
instead — `packaging/build_linux deb,rpm` — or pass `app` to stop after PyInstaller and
run the result straight out of `dist/sheaf/`. A missing `dpkg-deb` or `rpmbuild`
is reported and skipped rather than failing the build; a missing `appimagetool` is an
error, since nothing else can produce an AppImage.

The `.deb` and `.rpm` are built by [packaging/make_linux_package](packaging/make_linux_package)
from the PyInstaller bundle as it stands, with no AppDir in between. Both install it under
`/opt/sheaf`, with a wrapper in `/usr/bin`, the desktop entry, the 256×256 icon
and `COPYING` in the usual places. `/opt` keeps the bundle's own layout intact — it carries
a private Qt and finds its catalogues next to the executable, exactly as it does inside the
AppImage — and the FHS reserves `/opt` for self-contained packages like this one. The
`.deb` gets real dependencies: every bundled ELF object is run through `dpkg-shlibdeps`,
so a library we ship resolves to itself and only what the system must supply is listed.
The `.rpm` turns the equivalent machinery off (`AutoReqProv: no`) rather than advertise the
bundled Qt sonames to the rest of the system.

The build also drops one Qt plugin the PySide6 wheel collects but no machine can load:
`libqtiff.so`, which wants `libtiff.so.5` while current distributions ship `libtiff.so.6`.
It is dead weight here rather than a lost format — images are imported through img2pdf,
which decodes with Pillow and its own bundled `libtiff.so.6`, so `*.tif` works on every
platform without Qt ever decoding an image file.

### Version numbers

The version is four parts, `0.1.0.1349`:

- `0.1.0` is `__version__` in [sheaf/\_\_init\_\_.py](sheaf/__init__.py),
  the single place it is written down. `pyproject.toml` must agree, and
  `tests/test_packaging.py` fails if it drifts.
- `1349` is the build number: `git rev-list --count HEAD`. Nothing is typed by hand, and
  the number identifies the exact commit an installer was cut from.

[tools/gen_version_build.py](tools/gen_version_build.py) writes it to two generated,
uncommitted files — `sheaf/version_build`, which PyInstaller bundles so the
frozen app can report a build number without git, and `build/installer_version`, which
the Inno Setup script reads. Running from a source checkout needs neither: the package
asks git directly. **Help ▸ About** shows `0.1.0 (1349)`.

The version reaches the installer through a file rather than an `ISCC /D` argument on
purpose. Git Bash rewrites any argument that looks like a Unix path, so
`/DMyAppVersion=…` arrives as `C:\Program Files\Git\DMyAppVersion=…`, while the `//`
escape that fixes that is passed through literally by Cygwin. A file works in both, in
cmd, and in the Inno Setup IDE.

### Releases

A release is built on GitHub, not by hand: **Actions ▸ Release ▸ Run workflow**
([.github/workflows/release.yml](.github/workflows/release.yml)). Given a tag, it builds all
five installers — the macOS one signed and notarised with the secrets of the
`macos-signing` environment, which waits for approval — tests each, and attaches them with
`SHA256SUMS` to a draft release whose text is the top section of
[docs/ReleaseNotes.md](docs/ReleaseNotes.md). Publishing the draft is what makes it public.

After a release, the first commit has to bump the version and roll the release notes over:
`sheaf/_release_guard.py` stops the application, every build script and CI until the
version names a release not yet tagged and the notes have a section for the one that was.

### Code signing

macOS signing and notarisation are opt-in and read from the environment, so no Developer
ID is committed to this public repository:

```bash
export CODESIGN_IDENTITY="Developer ID Application: Your Name (TEAMID)"
export NOTARY_PROFILE="notarytool-profile"
packaging/build_mac dmg
```

Without them the build succeeds unsigned, and Gatekeeper warns on first launch.
Windows builds are unsigned.

## Documentation

**Help ▸ User Guide** inside the application covers reading, marking up, forms and
arranging, the keyboard and mouse, and where settings are kept. **Help ▸ Release Notes**
lists what each release added; its text is
[docs/ReleaseNotes.md](docs/ReleaseNotes.md), the one document the application reads.

[project/](project/) holds the project documentation — start at
[project/README.md](project/README.md). The port itself is
[project/PORTING-NOTES.md](project/PORTING-NOTES.md); the numbered decisions are in
[project/DECISIONS.md](project/DECISIONS.md), the measured library behaviour in
[project/FINDINGS.md](project/FINDINGS.md), and the reasoning behind the interface in
[project/DESIGN.md](project/DESIGN.md).

## Configuration

Settings are stored through `QSettings` in the per-user location for the platform — on
Windows, the registry under `HKEY_CURRENT_USER\Software\Sheaf`. Settings kept while
this was PDF Arranger Qt are copied across once, on the first start under the new
name, so nothing is lost to the rename. There is no
configuration file to edit by hand; everything, including keyboard shortcuts, is in
**Edit ▸ Preferences**.

## License

Sheaf is free software, licensed under the GNU General Public License version 3 or
later — see [COPYING](COPYING).

Copyright © 2008–2017 Konstantinos Poulios, 2018–2025 Jerome Robert and contributors,
2026 David Smith.
