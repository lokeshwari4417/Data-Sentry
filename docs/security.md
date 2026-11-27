# DataSentry – Security Architecture, Forensics & Threat Model

DataSentry treats data security and privacy not as an add-on, but as the fundamental core of the system.

---

## 1. Zero Cloud AI Exposure Principle

Conventional modern tools transmit user documents to third-party Large Language Model APIs (e.g. OpenAI GPT-4, Google Gemini API, Claude) over the internet. This creates an immediate compliance violation under GDPR, HIPAA, and the Indian Digital Personal Data Protection Act (DPDP), exposing the very confidential data the user was attempting to protect.

**DataSentry Guarantees:**
- **100% Local Inference**: All Named Entity Recognition (spaCy), pattern matching, Verhoeff/Luhn checksum algorithms, and OCR operations execute inside the local host boundary.
- **Zero External Transmissions**: Uploaded files, extracted text tokens, and redacted outputs are never transmitted outside the customer's deployment infrastructure.

---

## 2. Permanent Irreversible Redaction vs. Superficial Masking

A common failure mode in standard PDF and document editors is **Superficial Masking**: drawing a solid black vector rectangle over confidential text. In these naive implementations:
- The underlying text glyph stream remains present in the PDF file structure.
- Anyone can highlight the text beneath the rectangle, press `Ctrl+C`, and recover the confidential information.
- Ordinary text extractors (such as `pdftotext`, `fitz.get_text()`, or `pdfplumber`) immediately extract the confidential content.
- Clickable link annotations (e.g. `mailto:secret.user@corp.com`) remain active beneath the black rectangle.
- Incremental saves append an update table to the end of the file, leaving the unredacted original in the prior revision body.

### How DataSentry Implements Permanent Redaction:

### 2.1 PDF Hardened Redaction Pipeline
1. **Underlying Glyph & Font Stream Purging**: DataSentry utilizes PyMuPDF's native redaction annotations (`page.add_redact_annot()`) followed by `page.apply_redactions()`. This operation physically deletes character glyphs, matrix positioning instructions, and font stream associations from the page stream.
2. **Link Annotation URI Scrubbing**: Ordinary PDF redaction ignores interactive link objects. DataSentry iterates through `page.get_links()`. If any link URI contains the target sensitive text (e.g. `mailto:victim@example.com`, `tel:+919876543210`, or API key query parameters), the link annotation is permanently deleted via `page.delete_link()`.
3. **Annotation & Bookmark Sanitization**: Sticky notes, popups, and Table of Contents (TOC) bookmarks are scanned and sanitized.
4. **Complete Metadata & XMP XML Stream Destruction**: PyMuPDF updates the classic `/Info` dictionary, but modern PDFs retain a raw XMP XML metadata packet (`/Root/Metadata`). DataSentry invokes `doc.del_xml_metadata()` to wipe the raw XMP stream, eliminating historical Dublin Core/Adobe metadata leaks.
5. **Incremental Revision Elimination**: DataSentry never saves incrementally. It enforces `doc.save(garbage=4, deflate=True, clean=True, linear=False)`. This wipes unreferenced objects, orphaned streams, and rebuilds the cross-reference (xref) table from object 1.

### 2.2 DOCX Multi-Layer OpenXML Scrubbing
1. **Paragraphs & Table Cells**: Text runs (`<w:r>/<w:t>`) are updated to replacement labels (`[REDACTED]` or `████████`).
2. **Headers & Footers**: All document sections are traversed to scrub headers (`w:header`) and footers (`w:footer`).
3. **Direct ZIP Archive Byte Inspection**: Because Microsoft Word frequently fragments single words across multiple `<w:r>` tags due to spellcheck or editing history, DataSentry unpacks the `.docx` zip archive and conducts a secondary byte-level string scrub across all XML files (`word/document.xml`, `word/header*.xml`, `word/footer*.xml`, `word/comments.xml`, `docProps/core.xml`).

### 2.3 Image Pixel Destruction & EXIF Scrubbing
1. **Destructive Overwrite**: Pixels inside the target bounding box `[x0, y0, x1, y1]` are permanently overwritten with solid RGB color values in the uncompressed raster matrix.
2. **EXIF & Metadata Stripping**: All EXIF tags, GPS coordinates, device serial numbers, and thumbnail caches are cleared via `img.info.clear()`.

---

## 3. 5-Point Forensic Verification Suite

DataSentry enforces a strict **Never Mark Safe If Verification Fails** mandate. If a single check fails or a residual leak is detected, `passed` is immediately set to `False`:

1. **Check 1: File Integrity & Reopening**: Confirms the output file opens cleanly in its native parser (PyMuPDF for PDF, python-docx for DOCX, Pillow for images) without structure corruption.
2. **Check 2: Text Extraction & Copy-Paste Rescan**: Re-extracts full plain text from the generated document and scans case-insensitively for every redacted target string.
3. **Check 3: Underlying Object / Stream & OpenXML Inspection**:
   - **PDF**: Inspects raw decompressed page streams, font glyphs, and link annotation URIs.
   - **DOCX**: Unpacks the `.docx` archive and directly inspects `word/document.xml`, `word/header*.xml`, `word/footer*.xml`, and `word/comments.xml`.
4. **Check 4: Metadata Sanitization Check**: Verifies that neither `/Info`, raw XMP XML packets, nor DOCX `docProps/core.xml` contain target sensitive tokens.
5. **Check 5: Strict Anti-Leak Safety Verdict Rule**: A document is certified safe (`passed: true`) if and only if `remaining_leaks_count == 0` and all 4 forensic checks pass.

---

## 4. Verification Scope & Technical Boundaries

To maintain rigorous scientific and legal clarity, the verification suite defines explicit operational boundaries:

### What DataSentry Verification Guarantees:
- **100% Text Layer Elimination**: Selected sensitive strings are completely erased from the document's readable text stream, copy-paste buffer, and search index.
- **Link & Metadata Sanitization**: Interactive link URIs and metadata packets do not leak the designated sensitive strings.
- **Underlying File Structure Cleansing**: OpenXML parts and PDF content streams do not retain unreferenced string fragments of selected entities.

### Technical Boundaries & What Remains Outside Scope:
- **Unselected Entities**: The verifier verifies that *selected* entities were permanently purged. If a user chooses to ignore an entity during the redaction workspace stage, that unselected text remains in the document as intended by the user.
- **Physical Scan Steganography / Micro-Pixel Artefacts**: On scanned raster images, if a user manually draws a box that only partially covers a physical digit (e.g. covering 9 digits of a 10-digit number), the unselected exposed pixels remain visible.
- **External Linked Resources**: If a PDF contains an external hyperlink pointing to an external website containing sensitive data, DataSentry cleans the URI string if it matches a selected entity, but cannot modify the external third-party server.

---

## 5. Threat Model & Protections

| Threat Category | Potential Attack Vector | DataSentry Defense Implementation |
| :--- | :--- | :--- |
| **Path Traversal** | Malicious filename such as `../../etc/passwd` | Filenames on disk are replaced with random RFC 4122 v4 UUIDs; original filenames are sanitized. |
| **Malicious File Upload** | Uploading `.exe`, `.bat`, `.sh`, or oversized payload | Strict extension whitelist, MIME type verification, 25MB file size limit enforced in chunks. |
| **Information Disclosure** | Unhandled server exceptions leaking stack traces | Global FastAPI exception handler traps all unhandled exceptions and returns generic error responses while logging internally. |
| **Credential Interception** | Weak password storage or plain-text transmission | Passwords hashed using industry-standard BCrypt (12 rounds). Secure JWT authentication with short-lived access tokens and refresh rotation. |
| **Data Leak in Audit Logs** | Storing raw Aadhaar or PAN values in audit databases | Sanitization interceptor cleans sensitive keys (`password`, `raw_text`, `secret`) and stores masked hashes only. |
| **Incremental PDF Revisions** | Extracting previous document version from file trailer | PyMuPDF `garbage=4, clean=True` rewrites xref table from scratch, purging earlier revisions. |
| **Hidden Link URI Leakage** | Clicking redacted black rectangle to reveal `mailto:` | Link annotation scanner identifies and deletes any link annotation matching target sensitive strings. |
| **XMP XML Metadata Leakage** | Inspecting Dublin Core/Photoshop XML stream in PDF | Complete deletion of XMP metadata packet via `doc.del_xml_metadata()`. |
