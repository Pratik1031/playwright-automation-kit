"""
PDFValidator — validates PDF content, structure, and data.

Supports:
  - Text content extraction and assertion
  - Table data extraction via pdfplumber
  - Page count validation
  - Metadata checks
  - Download wait + file integrity checks
"""
import logging
import os
import time
from pathlib import Path
from typing import Optional
import pdfplumber
from pypdf import PdfReader

logger = logging.getLogger(__name__)


class PDFValidator:
    """
    Validates PDF files for content, structure, and data accuracy.

    Usage:
        validator = PDFValidator("reports/downloads/invoice.pdf")
        validator.assert_page_count(2)
        validator.assert_text_present("Invoice #12345")
        validator.assert_text_not_present("ERROR")
        table = validator.extract_table(page_num=0)
    """

    def __init__(self, file_path: str):
        self.file_path = Path(file_path)
        self._validate_file_exists()
        self._text_cache: Optional[str] = None

    def _validate_file_exists(self) -> None:
        if not self.file_path.exists():
            raise FileNotFoundError(f"PDF not found: {self.file_path}")
        if self.file_path.stat().st_size == 0:
            raise ValueError(f"PDF file is empty: {self.file_path}")
        logger.info(f"PDF loaded: {self.file_path} ({self.file_path.stat().st_size} bytes)")

    # ── Text extraction ───────────────────────────────────────────────────────

    def extract_all_text(self) -> str:
        """Extract all text from the entire PDF."""
        if self._text_cache:
            return self._text_cache
        with pdfplumber.open(self.file_path) as pdf:
            pages_text = [page.extract_text() or "" for page in pdf.pages]
        self._text_cache = "\n".join(pages_text)
        return self._text_cache

    def extract_page_text(self, page_num: int) -> str:
        """Extract text from a specific page (0-indexed)."""
        with pdfplumber.open(self.file_path) as pdf:
            if page_num >= len(pdf.pages):
                raise IndexError(f"Page {page_num} doesn't exist. PDF has {len(pdf.pages)} pages.")
            return pdf.pages[page_num].extract_text() or ""

    def extract_table(self, page_num: int = 0) -> list[list]:
        """
        Extract first table from a page.
        Returns list of rows, each row is a list of cell values.
        """
        with pdfplumber.open(self.file_path) as pdf:
            page = pdf.pages[page_num]
            table = page.extract_table()
            if not table:
                raise ValueError(f"No table found on page {page_num}")
            return table

    def extract_all_tables(self) -> list[list[list]]:
        """Extract all tables from all pages."""
        all_tables = []
        with pdfplumber.open(self.file_path) as pdf:
            for page in pdf.pages:
                tables = page.extract_tables()
                all_tables.extend(tables)
        return all_tables

    def get_metadata(self) -> dict:
        """Extract PDF metadata (author, title, creation date, etc.)."""
        reader = PdfReader(str(self.file_path))
        meta = reader.metadata or {}
        return dict(meta)

    def get_page_count(self) -> int:
        reader = PdfReader(str(self.file_path))
        return len(reader.pages)

    # ── Assertions ────────────────────────────────────────────────────────────

    def assert_page_count(self, expected: int) -> None:
        actual = self.get_page_count()
        assert actual == expected, f"Expected {expected} pages, got {actual}"
        logger.info(f"✓ Page count: {actual}")

    def assert_text_present(self, expected_text: str, case_sensitive: bool = True) -> None:
        full_text = self.extract_all_text()
        search_in = full_text if case_sensitive else full_text.lower()
        search_for = expected_text if case_sensitive else expected_text.lower()
        assert search_for in search_in, (
            f"Text '{expected_text}' not found in PDF.\n"
            f"Extracted text (first 500 chars):\n{full_text[:500]}"
        )
        logger.info(f"✓ Text present: '{expected_text}'")

    def assert_text_not_present(self, unexpected_text: str) -> None:
        full_text = self.extract_all_text()
        assert unexpected_text not in full_text, (
            f"Unexpected text '{unexpected_text}' found in PDF."
        )
        logger.info(f"✓ Text absent: '{unexpected_text}'")

    def assert_all_texts_present(self, texts: list[str]) -> None:
        for text in texts:
            self.assert_text_present(text)

    def assert_page_contains(self, page_num: int, expected_text: str) -> None:
        page_text = self.extract_page_text(page_num)
        assert expected_text in page_text, (
            f"Text '{expected_text}' not found on page {page_num}.\n"
            f"Page text: {page_text[:300]}"
        )
        logger.info(f"✓ Page {page_num} contains: '{expected_text}'")

    def assert_table_cell(self, page_num: int, row: int, col: int, expected_value: str) -> None:
        table = self.extract_table(page_num)
        actual = table[row][col]
        assert actual == expected_value, (
            f"Table[{row}][{col}] expected '{expected_value}', got '{actual}'"
        )
        logger.info(f"✓ Table cell [{row}][{col}] = '{expected_value}'")

    def assert_metadata_field(self, field: str, expected_value: str) -> None:
        meta = self.get_metadata()
        actual = meta.get(f"/{field}", meta.get(field, ""))
        assert expected_value in str(actual), (
            f"Metadata '{field}': expected '{expected_value}', got '{actual}'"
        )

    # ── Static helpers ────────────────────────────────────────────────────────

    @staticmethod
    def wait_for_download(directory: str, filename_contains: str = "", timeout: int = 15) -> str:
        """
        Waits for a PDF to appear in a directory and returns its path.
        Useful after triggering a PDF download in the browser.
        """
        deadline = time.time() + timeout
        while time.time() < deadline:
            files = [
                f for f in os.listdir(directory)
                if f.endswith(".pdf") and filename_contains in f
            ]
            if files:
                path = os.path.join(directory, sorted(files)[-1])
                logger.info(f"PDF downloaded: {path}")
                return path
            time.sleep(0.5)
        raise TimeoutError(
            f"PDF containing '{filename_contains}' not found in '{directory}' after {timeout}s"
        )
