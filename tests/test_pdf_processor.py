import sys
from types import ModuleType
import pytest

class DummyPage:
    def __init__(self, text):
        self.text = text
    def get_text(self, kind="text"):
        return self.text

class DummyDoc:
    def __init__(self, pages):
        self.pages = pages
        self.closed_called = False

    def __len__(self):
        return len(self.pages)

    def load_page(self, page_num):
        return self.pages[page_num]

    def close(self):
        self.closed_called = True

class FitzMock(ModuleType):
    def __init__(self):
        super().__init__("fitz")
        self.open_func = None
    def open(self, *args, **kwargs):
        if self.open_func:
            return self.open_func(*args, **kwargs)
        return DummyDoc([DummyPage("Default")])

fitz_mock = FitzMock()
sys.modules["fitz"] = fitz_mock

from backend.src.pdf_processor import PDFProcessor

@pytest.fixture
def mock_fitz():
    global fitz_mock
    fitz_mock.open_func = None
    return fitz_mock

def test_clean_text_basic():
    assert PDFProcessor.clean_text(None) == ""
    assert PDFProcessor.clean_text("") == ""
    
    raw = "This is a test with ﬁleguide, “quotes”, and ’apostrophe’."
    cleaned = PDFProcessor.clean_text(raw)
    assert "fileguide" in cleaned
    assert '"quotes"' in cleaned
    assert "'apostrophe'" in cleaned

def test_clean_text_hyphenation_and_newlines():
    raw = "re-\ntrieve the infor-\nmation.\n\nParagraph two with   spaces."
    cleaned = PDFProcessor.clean_text(raw)
    assert "retrieve" in cleaned
    assert "information." in cleaned
    assert "Paragraph two with spaces" in cleaned

def test_parse_pdf_success(mock_fitz, tmp_path):
    doc = DummyDoc([
        DummyPage("Page one text."),
        DummyPage(""),  # empty page should be skipped
        DummyPage("Page three text.")
    ])
    mock_fitz.open_func = lambda *args, **kwargs: doc

    processor = PDFProcessor()
    dummy_pdf = tmp_path / "sample.pdf"
    dummy_pdf.write_bytes(b"dummy pdf bytes")

    pages = processor.parse_pdf(str(dummy_pdf))
    assert len(pages) == 2
    assert pages[0]["text"] == "Page one text."
    assert pages[0]["page_number"] == 1
    assert pages[0]["source"] == "sample.pdf"
    assert pages[1]["text"] == "Page three text."
    assert pages[1]["page_number"] == 3
    assert pages[1]["source"] == "sample.pdf"
    assert doc.closed_called

def test_parse_pdf_error(mock_fitz, tmp_path):
    def bad_open(*args, **kwargs):
        raise Exception("File corrupted")
    mock_fitz.open_func = bad_open

    processor = PDFProcessor()
    dummy_pdf = tmp_path / "bad.pdf"

    with pytest.raises(RuntimeError) as exc_info:
        processor.parse_pdf(str(dummy_pdf), filename="custom.pdf")
    assert "Error parsing PDF file custom.pdf" in str(exc_info.value)

def test_parse_pdf_stream_success(mock_fitz):
    doc = DummyDoc([DummyPage("Stream page text.")])
    mock_fitz.open_func = lambda *args, **kwargs: doc

    processor = PDFProcessor()
    file_bytes = b"%PDF-1.4 stream content"

    pages = processor.parse_pdf_stream(file_bytes, filename="stream.pdf")
    assert len(pages) == 1
    assert pages[0]["text"] == "Stream page text."
    assert pages[0]["page_number"] == 1
    assert pages[0]["source"] == "stream.pdf"
    assert doc.closed_called

def test_parse_pdf_stream_error(mock_fitz):
    def bad_open(*args, **kwargs):
        raise Exception("Stream decode error")
    mock_fitz.open_func = bad_open

    processor = PDFProcessor()

    with pytest.raises(RuntimeError) as exc_info:
        processor.parse_pdf_stream(b"bad bytes", filename="bad_stream.pdf")
    assert "Error parsing PDF byte stream for bad_stream.pdf" in str(exc_info.value)
