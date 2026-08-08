import unittest
from tools.financial_tools import (
    calculate_cagr,
    calculate_roi,
    calculate_profit_margin,
    calculate_revenue_growth,
    calculate_percentage_change
)

class TestFinancialTools(unittest.TestCase):

    def test_percentage_change(self):
        # 100 to 150 is +50%
        res = calculate_percentage_change(100.0, 150.0)
        self.assertEqual(res.result, 50.0)
        self.assertEqual(res.formatted_result, "50.0%")
        
        # Division by zero
        with self.assertRaises(ValueError):
            calculate_percentage_change(0.0, 100.0)

    def test_cagr(self):
        # 100 to 180 over 3 years is approx 21.64% cagr
        res = calculate_cagr(100.0, 180.0, 3)
        self.assertAlmostEqual(res.result, 0.2164, places=4)
        self.assertEqual(res.formatted_result, "21.64%")
        
        # Invalid years bounds
        with self.assertRaises(ValueError):
            calculate_cagr(100.0, 180.0, 0)
        with self.assertRaises(ValueError):
            calculate_cagr(-50.0, 100.0, 3)

    def test_roi(self):
        res = calculate_roi(120.0, 150.0)
        self.assertEqual(res.result, 25.0)
        
        with self.assertRaises(ValueError):
            calculate_roi(0.0, 150.0)

    def test_profit_margin(self):
        # 30 profit on 150 revenue is 20%
        res = calculate_profit_margin(30.0, 150.0)
        self.assertEqual(res.result, 20.0)
        
        with self.assertRaises(ValueError):
            calculate_profit_margin(30.0, 0.0)

    def test_revenue_growth(self):
        res = calculate_revenue_growth(100.0, 125.0)
        self.assertEqual(res.result, 25.0)
        
        with self.assertRaises(ValueError):
            calculate_revenue_growth(0.0, 125.0)

if __name__ == "__main__":
    unittest.main()
