import unittest
import os
from unittest.mock import patch, MagicMock
from models.schemas import InvestmentReport
from workflows.sequential import save_report_to_disk
from config.settings import REPORT_DIR

class TestReportGeneration(unittest.TestCase):

    def setUp(self):
        # We ensure test report directory is used or exists
        REPORT_DIR.mkdir(parents=True, exist_ok=True)
        self.created_files = []

    def tearDown(self):
        # Clean up any created files
        for f in self.created_files:
            if os.path.exists(f):
                try:
                    os.remove(f)
                except Exception:
                    pass

    @patch("workflows.sequential.LongTermMemoryManager")
    def test_save_report_to_disk(self, mock_ltm_class):
        # Setup mock database manager
        mock_ltm_instance = MagicMock()
        mock_ltm_instance.get_investor_profile.return_value.name = "Test Analyst"
        mock_ltm_class.return_value = mock_ltm_instance
        
        # Assemble structured report
        report = InvestmentReport(
            company_name="Google",
            company_overview="Search engine company expanding in cloud and AI services.",
            industry="Internet & Tech",
            business_model="Ads, subscription, and cloud credits.",
            latest_news=["Google launches Gemini updates.", "Alphabet earnings beats estimates."],
            strengths=["Leading search market share.", "Deep AI infrastructure."],
            weaknesses=["High dependencies on ads revenue."],
            financial_highlights=["Revenue growth at +14% YoY."],
            growth_opportunities=["Cloud market expansion.", "Gemini enterprise monetization."],
            potential_risks=["Anti-trust lawsuits.", "Competitive LLM agents."],
            investment_summary="Google remains a strong tech player suitable for growth horizons."
        )
        
        # Save to disk
        file_path = save_report_to_disk(report, "Google", "Standard")
        self.created_files.append(file_path)
        
        # Verify file output
        self.assertTrue(os.path.exists(file_path))
        self.assertTrue(file_path.endswith(".md"))
        
        with open(file_path, "r") as f:
            content = f.read()
            
        self.assertIn("AlphaVest Capital — Investment Research Report", content)
        self.assertIn("Google", content)
        self.assertIn("Search engine company expanding in cloud", content)
        self.assertIn("Anti-trust lawsuits.", content)
        self.assertIn("Disclaimer:", content)
        
        # Verify database save was triggered
        mock_ltm_instance.add_report_metadata.assert_called_once()

if __name__ == "__main__":
    unittest.main()
