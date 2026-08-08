import unittest
from workflows.routing import route_intent
from models.schemas import CoordinatorIntent

class TestRouting(unittest.TestCase):

    def test_routing_heuristics(self):
        # We test the fallback parser checks directly since we are mocking LLM or testing keyword matching
        # 1. News query
        res = route_intent("What is the latest NVIDIA stock news?")
        self.assertEqual(res.intent, "NEWS")
        self.assertIn("NVIDIA", res.companies)
        
        # 2. Company Research
        res = route_intent("Research Tesla profile and business model")
        self.assertEqual(res.intent, "COMPANY_RESEARCH")
        self.assertIn("TESLA", res.companies)
        
        # 3. Calculation
        res = route_intent("Calculate CAGR from 50 to 120 over 4 years")
        self.assertEqual(res.intent, "FINANCIAL_CALCULATION")
        
        # 4. Comparison
        res = route_intent("Compare Google, Microsoft, and Amazon")
        self.assertEqual(res.intent, "MULTI_COMPANY_COMPARISON")
        self.assertIn("GOOGLE", res.companies)
        self.assertIn("MICROSOFT", res.companies)
        
        # 5. Email Report
        res = route_intent("Generate a report for NVIDIA and email it to user@example.com")
        self.assertEqual(res.intent, "EMAIL_REPORT")

if __name__ == "__main__":
    unittest.main()
