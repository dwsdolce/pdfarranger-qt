# Copyright (C) 2026 pdfarranger-qt contributors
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

"""Text search across the document.

Upstream used Poppler's ``find_text``; this searches the page's own text layer
through `find.TextSearch`, which is what makes "case sensitive" and "whole
words only" possible -- see that module for why `QPdfSearchModel` cannot do
either.

Search runs against the *edited* document rendered to memory, so a page that has
been cropped, rotated or merged is searched as it will be saved -- not as it sits
in the source file. That does mean the index is rebuilt when the document
changes, which is why ``invalidate()`` exists.

Hit-granular since the find dialog arrived. It still reports which *rows* match,
because selecting pages is what the grid does, but the hits behind those rows
are now addressable individually: the dialog lists them, and one cursor steps
through them in both reading and arranging mode.
"""

from typing import TYPE_CHECKING, List, Optional

from .find import Query, TextSearch

if TYPE_CHECKING:
    # Only the annotation on `rectangles` needs it, and that is a string. Left
    # unimported the name was undefined, which costs nothing until something
    # resolves the annotation -- `typing.get_type_hints`, a documentation
    # generator -- and then raises NameError for a type that was there all along.
    from PySide6.QtCore import QRectF

from .export import get_in_memory_pdf
from .render import MemoryDocument


class SearchIndex:
    """Finds every occurrence of a phrase, and which pages hold them."""

    def __init__(self):
        self._doc: Optional[MemoryDocument] = None
        self._search: Optional[TextSearch] = None
        self.query = Query()
        #: Whether `_search` is the reader's, used rather than owned.
        self._borrowed = False
        #: Called when the hits change after a search has returned -- a
        #: gradual search adding the pages it reads afterwards.
        self.on_change = None

    @property
    def phrase(self) -> str:
        """What is being searched for. Read by the window and the dialog."""
        return self.query.phrase

    def invalidate(self):
        """Drop the index; the next search rebuilds it."""
        if self._borrowed:
            # The reader's own: let go of it, and leave it to the reader.
            self._release()
            return
        if self._search is not None:
            # Deaf first: emptying it would otherwise report as hits gone.
            self._release()
            self._search.set_document(None)
        if self._doc is not None:
            self._doc.close()
        self._doc = None
        self._search = None

    def _ensure(self, pages, files) -> bool:
        if self._doc is not None:
            return True
        data = get_in_memory_pdf(list(pages), files)
        doc = MemoryDocument(data)
        if not doc.ok:
            doc.close()
            return False
        self._doc = doc
        # Gradual, like the reader's: the export has to be waited for, the
        # reading of its text -- twice as long again -- does not.
        self._search = TextSearch(gradual=True)
        self._search.changed.connect(self._changed)
        self._search.set_document(doc.document)
        return True

    def _release(self) -> None:
        if self._search is not None:
            try:
                self._search.changed.disconnect(self._changed)
            except (RuntimeError, TypeError):
                pass
        if self._borrowed:
            self._search = None
            self._borrowed = False

    def _changed(self) -> None:
        if self.on_change is not None:
            self.on_change()

    def search(self, query, pages, files, shown=None) -> List[int]:
        """Return the rows whose page contains a match -- so far, when the
        search is still reading its pages.

        ``query`` may be a `Query` or, for convenience at a call site that
        wants nothing but a phrase, a plain string.

        **``shown``, the reader's search, is used when given** rather than
        an index of this one's own: when the reader is current its document
        *is* the edited one, page for page, so the same text, rectangles and
        page numbers serve the grid -- read once, ahead of time, and with no
        export of the whole document to make one. A 388-page set of drawings
        spent 1.3 s exporting and 2.7 s more reading text a second time.
        """
        if isinstance(query, str):
            query = Query(query)
        self.query = query
        if shown is not None and shown.document() is not None:
            if self._search is not shown:
                self.invalidate()
                self._search = shown
                self._borrowed = True
                shown.changed.connect(self._changed)
            shown.set_query(query if query else Query())
            return shown.pages() if query else []
        if self._borrowed:
            self._release()
        if not query or not self._ensure(pages, files):
            if self._search is not None:
                self._search.set_query(Query())
            return []
        self._search.set_query(query)
        return self._search.pages()

    # -- results -----------------------------------------------------------

    @property
    def matches(self) -> List[int]:
        """Rows that contain at least one hit."""
        return [] if self._search is None else self._search.pages()

    @property
    def error(self) -> Optional[str]:
        return None if self._search is None else self._search.error

    def complete(self) -> bool:
        """Whether the search has read every page -- a gradual one, the
        reader's, may still be adding hits."""
        return self._search is None or self._search.complete()

    def count(self) -> int:
        """How many individual hits, as against how many pages."""
        return 0 if self._search is None else self._search.count()

    def hits(self):
        return [] if self._search is None else self._search.hits()

    def hit(self, index: int):
        return None if self._search is None else self._search.hit(index)

    def first_at_or_after(self, page: int) -> int:
        return -1 if self._search is None else self._search.first_at_or_after(page)

    def rectangles(self, row: int) -> List["QRectF"]:
        """Where the hits are on one page, in that page's own points.

        The index is built from ``get_in_memory_pdf``, so its pages are the
        *edited* ones: crop, rotation and scale are already applied, and a
        rectangle needs no transforming beyond a scale into thumbnail pixels.
        Verified against rotated and cropped pages, where `pagePointSize`
        matches `Page.width_in_points()` exactly.

        Resolved on demand, and this is the call that makes it worth being lazy
        about: see `find`'s module docstring for the 700 ms it saves.
        """
        if self._search is None or (self._doc is None and not self._borrowed):
            return []
        if not 0 <= row < self._search.page_count():
            return []
        out: List["QRectF"] = []
        for hit in self._search.hits_on_page(row):
            out.extend(hit.rectangles())
        return out
