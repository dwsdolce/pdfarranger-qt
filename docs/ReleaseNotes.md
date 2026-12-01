# Sheaf Release Notes

---

## Version {{version}} · Build {{build}}
### What's New Since 0.1.0

## Improvements

- While arranging, the status bar counts the selected pages: "3 of 40 pages selected".
- A PDF or image whose name has no extension, or one your system does not recognise, now opens. Sheaf looks at what is in the file rather than refusing it as an unknown format. Save writes such a PDF back where it came from, as Acrobat does.
- Save As, and every other command that saves a PDF, always ends the file's name in .pdf, even if you delete it in the dialog. Save As suggests the name of the file you opened.
- Japanese, Swedish, Occitan, Turkish and Russian take in newer translations by PDF Arranger's translators, in place of machine translations or older wording.

## Fixes

- Bookmarks keep their colour and bold or italic style when a single page is exported to its own file.
- An image too large to import is refused with a message, instead of failing with an error.
- On macOS, the Dock keeps Sheaf's rounded blue icon once Sheaf has started, instead of switching to the bare drawing.
- With Sheaf as your default PDF app, PDFs carry a Sheaf document icon — a blue page with Sheaf's drawing on it. On macOS it replaces the plain page wherever the Finder shows an icon rather than a preview of the first page; on Windows it replaces Sheaf's application icon in Explorer.

---

## Version 0.1.0 · Build 1557
### What's New Since PDF Arranger 1.14

The first release of Sheaf. Sheaf is a Qt port of
[PDF Arranger](https://github.com/pdfarranger/pdfarranger): everything
PDF Arranger 1.14 does, it does too — merge, split, reorder, rotate, crop,
overlay and impose pages, then save once. It is also a reader and a
reviewer: it shows a document as it reads, marks it up with comments, text
markup, drawings and stamps, carries a discussion on each mark with replies
and a review status, and fills in forms. This section lists what Sheaf adds.

---

## New Features

### Read Mode

- Documents open in **Read Mode**, a continuous page view for reading rather than arranging. **View ▸ Arrange Mode** (Ctrl+E) switches to the thumbnail grid and back, and the page you are on follows you between them.
- What you read is the document as edited: rotations, crops, deletions and reordering are all applied.
- **Continuous Scroll** or one page at a time, and **Facing Pages** for two pages side by side. Type a page number in the toolbar, or use **Go to Page** (Ctrl+G).
- Select and copy text by dragging, by word with a double-click, or from the keyboard with a text cursor.
- Click a link to follow it. Links within the document jump to the page; web and mail links open in your browser, and anything else is refused.
- Your place in each document is remembered.

### Bookmarks

- **View ▸ Bookmarks** (F4) shows the document's bookmarks beside the page. Click one to jump to it.
- Bookmarks can be edited, which PDF Arranger cannot do: add one at the page you are reading, named after the selected text; rename, re-home, delete, or drag to re-nest. **Style** sets a bookmark bold, italic or coloured.
- A bookmark whose page has been deleted is kept, greyed out, so you can point it somewhere else.
- Edits are saved with the document, and every one can be undone.
- **Move to Start**, **Move to End** and **Move to Page…** move pages a long way and keep their bookmarks with them.

### Markup

- Every mark carries a discussion: a note, replies, and a review status. Marks the document already had take part the same way, and can be changed like Sheaf's own.
- A tool strip in Read Mode marks up the page:
  - **Comments:** a note pinned to a point or to a run of words, a scalable comment, **Replace Selected Text**, **Insert Text**, a **Text Box** and **Attach File**.
  - **Text markup:** **Highlight**, **Underline** (straight or wavy) and **Strikethrough**.
  - **Drawing:** freehand **Draw**, **Line**, **Arrow**, **Rectangle**, **Oval**, **Polygon**, **Cloud**, **Connected Lines** and **Text Callout**.
  - **Stamps:** ready-made stamps such as Approved and Draft, worded in your language, and stamps of your own in categories.
- Every mark has a colour, an opacity, and a properties form for the rest. A mark can be moved, resized, locked or deleted, and every change can be undone.
- Each tool remembers how you last set it up.
- **Pan** drags the page instead of selecting text, for a touch screen. Holding the space bar does the same under any tool.

### Forms

- Filled forms show what they say, on screen and when printed.
- Fill in text fields and tick boxes. Tab and Shift+Tab move between fields in the order the form declares, and filling a field can be undone.
- A signed document opens read-only, so its signature is never broken by a save.

### Pages

- **Page ▸ Add Page Numbers…** and **Page ▸ Add Watermark…** draw text onto the selected pages, as a layer that can be undone.
- **Arrange ▸ Pages per Sheet…** tiles several pages onto one sheet (N-up), turning the sheet sideways when that makes the pages larger.
- **Page ▸ Compress Images** downsamples the images in a document and reports where the bytes went. On a 1,590-page handbook it made the file 42% smaller.

### Saving

- **Optimize for the web** (Preferences) lets a browser show the first page before the rest arrives.
- **File ▸ Remove All Metadata** saves a document with no title, author or record of what made it.
- **File ▸ Viewer Preferences…** sets how a reader opens the document, for example with the bookmarks showing.
- **File ▸ Repair Document…** rebuilds a damaged PDF.
- **File ▸ Unlock** saves an encrypted document without its password.

### Find

- **Edit ▸ Find** (Ctrl+F) opens a panel that stays open. It lists every match with the text around it, and counts matches rather than pages.
- **Case sensitive**, **Whole words only**, **Regular expression** and **Wrap around** options.

---

## Improvements

### Windows, macOS and Linux

- A native interface on each platform, with a menu bar and window titles the way the platform writes them.
- Installers for each: a Windows installer, a macOS disk image, and a Linux AppImage, `.deb` and `.rpm`.
- On macOS, a PDF opened from the Finder opens in Sheaf.
- Pages are drawn at the screen's full resolution.

### Languages

- The interface is complete in all 33 languages. Translations not written by a person are machine translations, marked in the catalogues for review.
- The language changes at once, without a restart.

### Everyday use

- **File ▸ Open Recent**.
- Every keyboard shortcut can be changed in **Preferences**.
- Thumbnails are drawn in the background, so a large document stays responsive, and a slow file shows that it is opening.
- The folder you open from and the folder you save to are remembered separately.
- **Help ▸ Release Notes** shows these notes.
