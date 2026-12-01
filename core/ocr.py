from pathlib import Path

def extract_text(file_path):
    """Extract text from PDF or image. Requires Tesseract installed for image OCR."""
    path = Path(file_path)
    suffix = path.suffix.lower()

    if suffix == ".pdf":
        try:
            import fitz
            doc = fitz.open(str(path))
            text = "\n".join(page.get_text() for page in doc).strip()
            if text:
                return text
            # Scanned PDF: render pages and pass them through Tesseract.
            import pytesseract
            from PIL import Image
            import io
            chunks = []
            for page in doc:
                pix = page.get_pixmap(matrix=fitz.Matrix(2, 2))
                image = Image.open(io.BytesIO(pix.tobytes("png")))
                chunks.append(pytesseract.image_to_string(image))
            return "\n".join(chunks).strip()
        except ImportError as exc:
            raise RuntimeError("Install PyMuPDF and pytesseract to process PDFs.") from exc

    try:
        import pytesseract
        from PIL import Image
        return pytesseract.image_to_string(Image.open(str(path))).strip()
    except ImportError as exc:
        raise RuntimeError("Install Pillow and pytesseract, and install Tesseract OCR on Windows.") from exc
