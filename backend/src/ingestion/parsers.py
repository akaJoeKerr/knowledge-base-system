"""File parsers for different document types"""
from abc import ABC, abstractmethod
from pathlib import Path
from typing import Optional


class BaseParser(ABC):
    """Base class for document parsers"""

    @abstractmethod
    def parse(self, file_path: str) -> str:
        """Parse file and return text content"""
        pass

    @abstractmethod
    def can_parse(self, file_path: str) -> bool:
        """Check if this parser can handle the file"""
        pass


class PDFParser(BaseParser):
    """Parser for PDF files"""

    def can_parse(self, file_path: str) -> bool:
        return Path(file_path).suffix.lower() == '.pdf'

    def parse(self, file_path: str) -> str:
        try:
            from PyPDF2 import PdfReader
            reader = PdfReader(file_path)
            text = ""
            for page in reader.pages:
                text += page.extract_text() + "\n"
            return text.strip()
        except Exception as e:
            raise Exception(f"PDF parsing failed: {str(e)}")


class MarkdownParser(BaseParser):
    """Parser for Markdown files"""

    def can_parse(self, file_path: str) -> bool:
        return Path(file_path).suffix.lower() in ['.md', '.markdown']

    def parse(self, file_path: str) -> str:
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return f.read()
        except UnicodeDecodeError:
            # Try with different encoding
            with open(file_path, 'r', encoding='gbk') as f:
                return f.read()


class TextParser(BaseParser):
    """Parser for plain text files"""

    def can_parse(self, file_path: str) -> bool:
        return Path(file_path).suffix.lower() == '.txt'

    def parse(self, file_path: str) -> str:
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return f.read()
        except UnicodeDecodeError:
            with open(file_path, 'r', encoding='gbk') as f:
                return f.read()


class HTMLParser(BaseParser):
    """Parser for HTML files"""

    def can_parse(self, file_path: str) -> bool:
        return Path(file_path).suffix.lower() in ['.html', '.htm']

    def parse(self, file_path: str) -> str:
        try:
            from bs4 import BeautifulSoup
            with open(file_path, 'r', encoding='utf-8') as f:
                html_content = f.read()
            soup = BeautifulSoup(html_content, 'html.parser')
            return soup.get_text(separator='\n', strip=True)
        except Exception as e:
            raise Exception(f"HTML parsing failed: {str(e)}")


class DocxParser(BaseParser):
    """Parser for Word documents"""

    def can_parse(self, file_path: str) -> bool:
        return Path(file_path).suffix.lower() == '.docx'

    def parse(self, file_path: str) -> str:
        try:
            from docx import Document
            doc = Document(file_path)
            text = ""
            for paragraph in doc.paragraphs:
                text += paragraph.text + "\n"
            return text.strip()
        except Exception as e:
            raise Exception(f"DOCX parsing failed: {str(e)}")


class ParserFactory:
    """Factory for getting the appropriate parser for a file"""

    def __init__(self):
        self.parsers = [
            PDFParser(),
            DocxParser(),
            MarkdownParser(),
            HTMLParser(),
            TextParser()
        ]

    def get_parser(self, file_path: str) -> Optional[BaseParser]:
        """Get the appropriate parser for the given file"""
        for parser in self.parsers:
            if parser.can_parse(file_path):
                return parser
        return None

    def parse_file(self, file_path: str) -> str:
        """Parse file using the appropriate parser"""
        parser = self.get_parser(file_path)
        if not parser:
            raise Exception(f"Unsupported file type: {file_path}")
        return parser.parse(file_path)


# Global parser factory instance
parser_factory = ParserFactory()
