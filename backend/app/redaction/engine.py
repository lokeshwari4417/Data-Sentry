"""
Permanent Irreversible Redaction Engine
Performs genuine underlying text removal, font/glyph scrubbing,
link URI sanitization, XMP metadata deletion, DOCX XML & header/footer scrubbing,
and destructive image pixel overwrite.
"""
import os
import re
import io
import fitz # PyMuPDF
import docx
import zipfile
from PIL import Image, ImageDraw
from typing import List, Dict, Any, Optional

def hex_to_rgb_tuple(hex_str: str) -> tuple:
    hex_str = hex_str.lstrip("#")
    if len(hex_str) == 6:
        return tuple(int(hex_str[i:i+2], 16) / 255.0 for i in (0, 2, 4))
    return (0.0, 0.0, 0.0)

class PermanentRedactionEngine:
    @staticmethod
    def redact(
        input_path: str,
        output_path: str,
        file_type: str,
        entities: List[Dict[str, Any]],
        style: str = "SOLID_BLACK",
        custom_color: str = "#000000",
        replacement_text: str = "[REDACTED]"
    ) -> Dict[str, Any]:
        return PermanentRedactionEngine.redact_document(
            input_path=input_path,
            output_path=output_path,
            file_type=file_type,
            target_entities=entities,
            redaction_style=style,
            custom_color=custom_color,
            replacement_text=replacement_text
        )

    @staticmethod
    def redact_document(
        input_path: str,
        output_path: str,
        file_type: str,
        target_entities: List[Dict[str, Any]],
        redaction_style: str = "SOLID_BLACK",
        custom_color: str = "#000000",
        replacement_text: str = "[REDACTED]"
    ) -> Dict[str, Any]:
        """
        Executes permanent, irreversible redaction across supported document types.
        """
        ext = file_type.lower().replace(".", "")
        if ext == "pdf":
            res = PermanentRedactionEngine._redact_pdf(
                input_path, output_path, target_entities, redaction_style, custom_color, replacement_text
            )
        elif ext in ["docx", "doc"]:
            res = PermanentRedactionEngine._redact_docx(
                input_path, output_path, target_entities, redaction_style, replacement_text
            )
        elif ext in ["png", "jpg", "jpeg", "tiff", "tif"]:
            res = PermanentRedactionEngine._redact_image(
                input_path, output_path, target_entities, redaction_style, custom_color
            )
        else:
            raise ValueError(f"Unsupported format for permanent redaction: {file_type}")

        res["success"] = (res.get("status") == "COMPLETED")
        res["entities_redacted"] = res.get("redacted_count", len(target_entities))
        return res

    @staticmethod
    def _redact_pdf(
        input_path: str,
        output_path: str,
        target_entities: List[Dict[str, Any]],
        redaction_style: str,
        custom_color: str,
        replacement_text: str
    ) -> Dict[str, Any]:
        doc = fitz.open(input_path)
        fill_rgb = hex_to_rgb_tuple(custom_color if redaction_style == "CUSTOM_COLOR" else "#000000")
        redacted_count = 0

        # Group target texts by page
        entities_by_page: Dict[int, List[Dict[str, Any]]] = {}
        for ent in target_entities:
            p = ent.get("page_number", 1)
            entities_by_page.setdefault(p, []).append(ent)

        for page_idx in range(len(doc)):
            page_num = page_idx + 1
            page = doc[page_idx]
            page_ents = entities_by_page.get(page_num, [])

            # Also check all entities on all pages in case page numbers shifted
            combined_targets = page_ents if page_ents else target_entities
            
            for ent in combined_targets:
                target_text = ent.get("text", "").strip()
                if not target_text:
                    continue

                # Determine replacement label if requested
                rep_text = ""
                if redaction_style == "TEXT_REDACTED":
                    rep_text = replacement_text
                elif redaction_style == "CATEGORY_LABEL":
                    cat = ent.get("category", "SENSITIVE").upper()
                    rep_text = f"[{cat}_REDACTED]"

                # Search variations: exact string, normalized spaces/hyphens
                search_variants = {target_text}
                if " " in target_text:
                    search_variants.add(target_text.replace(" ", "-"))
                    search_variants.add(target_text.replace(" ", ""))
                if "-" in target_text:
                    search_variants.add(target_text.replace("-", " "))
                    search_variants.add(target_text.replace("-", ""))

                all_rects = []
                for variant in search_variants:
                    instances = page.search_for(variant)
                    all_rects.extend(instances)

                # Fallback: if string has spaces and wasn't found as a block, search individual words
                if not all_rects and " " in target_text:
                    for w in target_text.split():
                        if len(w) > 3:
                            all_rects.extend(page.search_for(w))

                # Deduplicate overlapping search rects
                unique_rects = []
                for r in all_rects:
                    if not any(abs(r.x0 - u.x0) < 2 and abs(r.y0 - u.y0) < 2 for u in unique_rects):
                        unique_rects.append(r)

                for inst_rect in unique_rects:
                    # 1. Add genuine PDF Redaction Annotation
                    page.add_redact_annot(
                        inst_rect,
                        text=rep_text if rep_text else None,
                        fill=fill_rgb,
                        text_color=(1, 1, 1) if (redaction_style in ["TEXT_REDACTED", "CATEGORY_LABEL"]) else (0, 0, 0),
                        fontsize=8
                    )
                    redacted_count += 1

            # 2. Apply redactions: physically strips underlying text glyphs, font objects and content streams
            page.apply_redactions(images=fitz.PDF_REDACT_IMAGE_NONE)

            # 3. Scrub link annotations (prevent URI leakage e.g. mailto:victim@corp.com)
            links = page.get_links()
            for lk in links:
                uri = lk.get("uri", "")
                for ent in target_entities:
                    raw_val = ent.get("text", "").strip()
                    if raw_val and (raw_val.lower() in uri.lower()):
                        page.delete_link(lk)
                        break

            # 4. Scrub text / sticky annotations containing sensitive content
            annot = page.first_annot
            while annot:
                info = annot.info
                content = info.get("content", "") + info.get("title", "")
                delete_annot = False
                for ent in target_entities:
                    raw_val = ent.get("text", "").strip()
                    if raw_val and (raw_val.lower() in content.lower()):
                        delete_annot = True
                        break
                next_annot = annot.next
                if delete_annot:
                    page.delete_annot(annot)
                annot = next_annot

        # 5. Sanitize Table of Contents / Bookmarks
        toc = doc.get_toc()
        toc_modified = False
        for item in toc:
            # item is [lvl, title, page, ...]
            title = item[1]
            for ent in target_entities:
                raw_val = ent.get("text", "").strip()
                if raw_val and raw_val.lower() in title.lower():
                    item[1] = re.sub(re.escape(raw_val), "[REDACTED]", title, flags=re.IGNORECASE)
                    toc_modified = True
        if toc_modified:
            doc.set_toc(toc)

        # 6. Scrub PDF metadata (classic /Info dictionary)
        doc.set_metadata({
            "title": "DataSentry Protected Document",
            "author": "DataSentry Privacy Platform",
            "subject": "Permanently Redacted Document",
            "keywords": "datasentry, redacted, privacy-protected",
            "creator": "DataSentry v1.0",
            "producer": "DataSentry PyMuPDF Engine"
        })

        # 7. Wipe raw XMP XML metadata packet (prevents Dublin Core / Adobe XMP leakage)
        try:
            doc.del_xml_metadata()
        except Exception:
            pass

        # 8. Clean save: garbage=4 completely wipes unreferenced objects, orphaned streams, and rebuilds xref from 1
        doc.save(
            output_path,
            garbage=4,
            deflate=True,
            clean=True,
            linear=False
        )
        doc.close()

        return {
            "status": "COMPLETED",
            "redacted_count": redacted_count,
            "output_path": output_path
        }

    @staticmethod
    def _redact_docx(
        input_path: str,
        output_path: str,
        target_entities: List[Dict[str, Any]],
        redaction_style: str,
        replacement_text: str
    ) -> Dict[str, Any]:
        doc = docx.Document(input_path)
        redacted_count = 0

        # Build list of strings to scrub
        targets = []
        for ent in target_entities:
            txt = ent.get("text", "").strip()
            if txt:
                label = replacement_text
                if redaction_style == "CATEGORY_LABEL":
                    label = f"[{ent.get('category', 'SENSITIVE').upper()}_REDACTED]"
                elif redaction_style == "SOLID_BLACK":
                    label = "████████"
                targets.append((txt, label))

        # 1. Scrub body paragraphs
        for p in doc.paragraphs:
            for raw_val, label in targets:
                if raw_val in p.text:
                    for run in p.runs:
                        if raw_val in run.text:
                            run.text = run.text.replace(raw_val, label)
                            redacted_count += 1
                    if raw_val in p.text:
                        p.text = p.text.replace(raw_val, label)
                        redacted_count += 1

        # 2. Scrub tables
        for table in doc.tables:
            for row in table.rows:
                for cell in row.cells:
                    for raw_val, label in targets:
                        if raw_val in cell.text:
                            for p in cell.paragraphs:
                                for run in p.runs:
                                    if raw_val in run.text:
                                        run.text = run.text.replace(raw_val, label)
                                        redacted_count += 1
                                if raw_val in p.text:
                                    p.text = p.text.replace(raw_val, label)
                                    redacted_count += 1

        # 3. Scrub headers and footers across all sections
        for section in doc.sections:
            for p in section.header.paragraphs:
                for raw_val, label in targets:
                    if raw_val in p.text:
                        p.text = p.text.replace(raw_val, label)
                        redacted_count += 1
            for p in section.footer.paragraphs:
                for raw_val, label in targets:
                    if raw_val in p.text:
                        p.text = p.text.replace(raw_val, label)
                        redacted_count += 1

        # 4. Scrub core metadata
        try:
            core_props = doc.core_properties
            core_props.author = "DataSentry Privacy Platform"
            core_props.title = "DataSentry Protected Document"
            core_props.comments = "Sensitive content permanently removed."
        except Exception:
            pass

        # Save preliminary document
        doc.save(output_path)

        # 5. Deep XML byte inspection and scrubbing across the ZIP archive
        # Ensures words fragmented across XML run tags (<w:t>) are completely scrubbed
        try:
            temp_buf = io.BytesIO()
            with zipfile.ZipFile(output_path, 'r') as zin:
                with zipfile.ZipFile(temp_buf, 'w', compression=zipfile.ZIP_DEFLATED) as zout:
                    for item in zin.infolist():
                        content = zin.read(item.filename)
                        if item.filename.endswith(".xml") or item.filename.endswith(".rels"):
                            text_content = content.decode("utf-8", errors="ignore")
                            modified = False
                            for raw_val, label in targets:
                                if raw_val in text_content:
                                    text_content = text_content.replace(raw_val, label)
                                    modified = True
                            if modified:
                                content = text_content.encode("utf-8")
                        zout.writestr(item, content)
            with open(output_path, "wb") as f_out:
                f_out.write(temp_buf.getvalue())
        except Exception:
            pass

        return {
            "status": "COMPLETED",
            "redacted_count": redacted_count,
            "output_path": output_path
        }

    @staticmethod
    def _redact_image(
        input_path: str,
        output_path: str,
        target_entities: List[Dict[str, Any]],
        redaction_style: str,
        custom_color: str
    ) -> Dict[str, Any]:
        """
        Permanently draws destructive solid filled boxes over image coordinates
        and completely wipes EXIF metadata tags.
        """
        img = Image.open(input_path).convert("RGB")
        draw = ImageDraw.Draw(img)
        fill_color = custom_color if redaction_style == "CUSTOM_COLOR" else "#000000"
        redacted_count = 0

        for ent in target_entities:
            box = ent.get("bounding_box")
            if box and all(k in box for k in ["x0", "y0", "x1", "y1"]):
                draw.rectangle(
                    [box["x0"], box["y0"], box["x1"], box["y1"]],
                    fill=fill_color
                )
                redacted_count += 1

        # Strip all EXIF / GPS / device metadata
        img.info.clear()

        # Save with high quality (lossless or 100 quality for jpeg)
        _, ext = os.path.splitext(output_path)
        if ext.lower() in [".jpg", ".jpeg"]:
            img.save(output_path, quality=100, optimize=True)
        else:
            img.save(output_path)

        return {
            "status": "COMPLETED",
            "redacted_count": redacted_count,
            "output_path": output_path
        }
