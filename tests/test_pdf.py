import unittest
from unittest.mock import patch, MagicMock
from tools.pdf_tools import extract_and_chunk_pdf

class TestPDFTools(unittest.TestCase):

    @patch("tools.pdf_tools.PdfReader")
    @patch("os.path.exists")
    def test_pdf_extraction_and_chunking(self, mock_exists, mock_pdf_reader):
        mock_exists.return_value = True
        
        # Mock PdfReader behavior
        mock_reader_instance = MagicMock()
        mock_page_1 = MagicMock()
        mock_page_1.extract_text.return_value = "This is NVIDIA financial page 1 text showing huge growth."
        mock_page_2 = MagicMock()
        mock_page_2.extract_text.return_value = "This is page 2 text explaining research risks and competition."
        
        mock_reader_instance.pages = [mock_page_1, mock_page_2]
        mock_pdf_reader.return_value = mock_reader_instance
        
        # Execute chunker
        chunks = extract_and_chunk_pdf(
            file_path="mock_nvidia_report.pdf",
            company="NVIDIA",
            document_type="Annual Report",
            reporting_year="2025"
        )
        
        # Verify chunks
        self.assertTrue(len(chunks) > 0)
        
        # Verify metadata
        first_chunk = chunks[0]
        self.assertEqual(first_chunk.metadata["filename"], "mock_nvidia_report.pdf")
        self.assertEqual(first_chunk.metadata["company"], "NVIDIA")
        self.assertEqual(first_chunk.metadata["document_type"], "Annual Report")
        self.assertEqual(first_chunk.metadata["reporting_year"], "2025")
        self.assertIn("page", first_chunk.metadata)

if __name__ == "__main__":
    unittest.main()
