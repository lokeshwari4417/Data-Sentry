"""
Document Text Extraction Pipeline
Supports PDF (PyMuPDF & pdfplumber), DOCX (python-docx), and Images (OpenCV/OCR).
Preserves page structures, text coordinates, and bounding rectangles.
"""
import os
import fitz # PyMuPDF
import docx
from typing import Dict, Any, List, Optional
from app.document_processing.ocr_engine import perform_ocr

class DocumentExtractor:
    @staticmethod
    def extract(file_path: str, file_type: str) -> Dict[str, Any]:
        ext = file_type.lower().replace(".", "")
        if ext == "pdf":
            return DocumentExtractor._extract_pdf(file_path)
        elif ext in ["docx", "doc"]:
            return DocumentExtractor._extract_docx(file_path)
        elif ext in ["png", "jpg", "jpeg", "tiff", "tif"]:
            return DocumentExtractor._extract_image(file_path)
        else:
            raise ValueError(f"Unsupported document format: {file_type}")

    @staticmethod
    def _extract_pdf(file_path: str) -> Dict[str, Any]:
        """Extracts text and word bounding rects from PDF using PyMuPDF."""
        doc = fitz.open(file_path)
        page_texts: Dict[str, str] = {}
        page_words: Dict[str, List[Dict[str, Any]]] = {}
        full_text_parts = []
        has_images = False
        total_text_len = 0

        for page_num in range(len(doc)):
            page = doc[page_num]
            text = page.get_text("text")
            page_key = str(page_num + 1)
            page_texts[page_key] = text
            full_text_parts.append(text)
            total_text_len += len(text.strip())

            if len(page.get_images()) > 0:
                has_images = True

            # Extract word bounding rectangles for highlighting and redaction
            words = page.get_text("words") # (x0, y0, x1, y1, "word", block_no, line_no, word_no)
            box_list = []
            for w in words:
                box_list.append({
                    "x0": float(w[0]),
                    "y0": float(w[1]),
                    "x1": float(w[2]),
                    "y1": float(w[3]),
                    "text": w[4]
                })
            page_words[page_key] = box_list

        is_scanned = (total_text_len == 0 and has_images)

        # If purely scanned PDF (zero embedded text with images), perform OCR
        if is_scanned and len(doc) > 0:
            full_text_parts = []
            for page_num in range(min(5, len(doc))): # Process up to first 5 pages for scanned docs
                page = doc[page_num]
                pix = page.get_pixmap(dpi=150)
                temp_img_path = f"{file_path}_temp_p{page_num}.png"
                pix.save(temp_img_path)
                try:
                    ocr_text, ocr_boxes = perform_ocr(temp_img_path)
                    page_texts[str(page_num + 1)] = ocr_text
                    page_words[str(page_num + 1)] = ocr_boxes
                    full_text_parts.append(ocr_text)
                finally:
                    if os.path.exists(temp_img_path):
                        os.remove(temp_img_path)

        page_count = len(doc)
        doc.close()

        return {
            "page_count": page_count,
            "page_texts": page_texts,
            "page_words": page_words,
            "full_text": "\n\n".join(full_text_parts),
            "is_scanned": is_scanned
        }

    @staticmethod
    def _extract_docx(file_path: str) -> Dict[str, Any]:
        """Extracts text paragraphs and tables from DOCX document."""
        doc = docx.Document(file_path)
        paragraphs = []
        for p in doc.paragraphs:
            if p.text.strip():
                paragraphs.append(p.text)

        # Extract tables
        for table in doc.tables:
            for row in table.rows:
                row_text = [cell.text.strip() for cell in row.cells if cell.text.strip()]
                if row_text:
                    paragraphs.append(" | ".join(row_text))

        full_text = "\n".join(paragraphs)
        page_texts = {"1": full_text}
        page_words = {"1": []}

        return {
            "page_count": 1,
            "page_texts": page_texts,
            "page_words": page_words,
            "full_text": full_text,
            "is_scanned": False
        }

    @staticmethod
    def _extract_image(file_path: str) -> Dict[str, Any]:
        """Extracts text and bounding boxes from image using OCR engine."""
        ocr_text, ocr_boxes = perform_ocr(file_path)
        return {
            "page_count": 1,
            "page_texts": {"1": ocr_text},
            "page_words": {"1": ocr_boxes},
            "full_text": ocr_text,
            "is_scanned": True
        }
