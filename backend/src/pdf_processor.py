import re
import fitz  # PyMuPDF
import os
from typing import List, Dict, Any

class PDFProcessor:
    """Class to parse, clean, and structure text extracted from PDF research papers."""

    @staticmethod
    def clean_text(text: str) -> str:
        """Applies cleaning rules to raw extracted text.
        
        Args:
            text: The raw text string.
            
        Returns:
            A cleaned and normalized text string.
        """
        if not text:
            return ""
            
        # 1. Replace ligatures and common PDF encoding issues
        text = text.replace("ﬁ", "fi").replace("ﬂ", "fl").replace("’", "'").replace("“", '"').replace("”", '"')
        
        # 2. Fix hyphenated words broken across line breaks (e.g., "re-\ntrieve" -> "retrieve")
        text = re.sub(r'(\w+)-\s*\n\s*(\w+)', r'\1\2', text)
        
        # 3. Replace single line breaks with space, unless it looks like a paragraph ending
        # If there are two or more line breaks, keep them as paragraph markers (temporarily \n\n)
        text = re.sub(r'(?<!\n)\n(?!\n)', ' ', text)
        
        # 4. Remove multiple consecutive spaces or tabs
        text = re.sub(r'[ \t]+', ' ', text)
        
        # 5. Clean up multiple newlines to standard double newlines
        text = re.sub(r'\n\s*\n+', '\n\n', text)
        
        # 6. Strip leading/trailing whitespaces
        return text.strip()

    def parse_pdf(self, file_path: str, filename: str = None) -> List[Dict[str, Any]]:
        """Parses a PDF file from a path and returns structured pages with metadata.
        
        Args:
            file_path: Absolute path to the PDF file.
            filename: The visual name of the file (defaults to basename).
            
        Returns:
            A list of dicts, each representing a page:
            [{"text": "...", "page_number": 1, "source": "paper.pdf"}]
        """
        if not filename:
            filename = os.path.basename(file_path)
            
        pages_data = []
        
        try:
            # Open PDF with PyMuPDF
            doc = fitz.open(file_path)
            
            for page_num in range(len(doc)):
                page = doc.load_page(page_num)
                raw_text = page.get_text("text")
                cleaned_text = self.clean_text(raw_text)
                
                # We skip empty pages (e.g. pages that are just figures or cover pages without text)
                if cleaned_text:
                    pages_data.append({
                        "text": cleaned_text,
                        "page_number": page_num + 1,  # 1-indexed for reader convenience
                        "source": filename
                     })
                    
            doc.close()
        except Exception as e:
            raise RuntimeError(f"Error parsing PDF file {filename}: {str(e)}")
            
        return pages_data

    def parse_pdf_stream(self, file_bytes: bytes, filename: str) -> List[Dict[str, Any]]:
        """Parses a PDF file from a byte stream (e.g., FastAPI file uploader).
        
        Args:
            file_bytes: Raw bytes of the uploaded PDF file.
            filename: The name of the file.
            
        Returns:
            A list of dicts, each representing a page.
        """
        pages_data = []
        
        try:
            doc = fitz.open(stream=file_bytes, filetype="pdf")
            
            for page_num in range(len(doc)):
                page = doc.load_page(page_num)
                raw_text = page.get_text("text")
                cleaned_text = self.clean_text(raw_text)
                
                if cleaned_text:
                    pages_data.append({
                        "text": cleaned_text,
                        "page_number": page_num + 1,
                        "source": filename
                    })
                    
            doc.close()
        except Exception as e:
            raise RuntimeError(f"Error parsing PDF byte stream for {filename}: {str(e)}")
            
        return pages_data
