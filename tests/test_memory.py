import unittest
import os
import time
from unittest.mock import patch
from models.schemas import InvestorProfile
from memory.long_term_memory import LongTermMemoryManager

TEST_DB_PATH = "data/alphavest_test.db"

class TestLongTermMemory(unittest.TestCase):

    def setUp(self):
        # Patch the database path in settings/long_term_memory to use test database
        self.patcher = patch("memory.long_term_memory.DB_PATH", TEST_DB_PATH)
        self.mock_db_path = self.patcher.start()
        
        # Clean up any leftover database file
        if os.path.exists(TEST_DB_PATH):
            os.remove(TEST_DB_PATH)
            
        self.ltm = LongTermMemoryManager()

    def tearDown(self):
        self.patcher.stop()
        if os.path.exists(TEST_DB_PATH):
            try:
                os.remove(TEST_DB_PATH)
            except Exception:
                pass

    def test_investor_profile(self):
        # Verify the seeded profile exists
        profile = self.ltm.get_investor_profile()
        self.assertEqual(profile.name, "AlphaVest Investor")
        
        # Save a new profile
        new_prof = InvestorProfile(
            name="John Doe",
            risk_profile="High",
            preferred_industries=["Technology", "Energy"],
            investment_style="Value",
            investment_horizon="10+ years",
            frequently_researched=[],
            custom_preferences="ESG priority"
        )
        
        self.ltm.save_investor_profile(new_prof)
        
        # Fetch and verify
        updated_profile = self.ltm.get_investor_profile()
        self.assertEqual(updated_profile.name, "John Doe")
        self.assertEqual(updated_profile.risk_profile, "High")
        self.assertIn("Technology", updated_profile.preferred_industries)
        self.assertEqual(updated_profile.investment_style, "Value")

    def test_chat_history(self):
        session_id = "test_session_123"
        self.ltm.add_chat_message(session_id, "user", "Hello assistant")
        self.ltm.add_chat_message(session_id, "assistant", "Hello! How can I help you?")
        
        history = self.ltm.get_chat_history(session_id)
        self.assertEqual(len(history), 2)
        self.assertEqual(history[0]["role"], "user")
        self.assertEqual(history[0]["message"], "Hello assistant")
        
        # Clear history
        self.ltm.clear_chat_history(session_id)
        history_after = self.ltm.get_chat_history(session_id)
        self.assertEqual(len(history_after), 0)

    def test_report_metadata(self):
        report_id = "rep_test_1"
        self.ltm.add_report_metadata(
            report_id=report_id,
            company="Tesla",
            filename="tesla_report.md",
            report_type="Standard",
            user_name="John Doe"
        )
        
        reports = self.ltm.get_reports_metadata()
        self.assertEqual(len(reports), 1)
        self.assertEqual(reports[0]["company"], "Tesla")
        self.assertEqual(reports[0]["filename"], "tesla_report.md")
        
        # Delete report metadata
        self.ltm.delete_report_metadata(report_id)
        reports_after = self.ltm.get_reports_metadata()
        self.assertEqual(len(reports_after), 0)

if __name__ == "__main__":
    unittest.main()
