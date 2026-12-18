import unittest
from unittest.mock import patch, MagicMock
from src.sales_summary import generate_sales_summary

class TestSalesSummary(unittest.TestCase):

    @patch('src.sales_summary.logging')
    @patch('src.sales_summary.fetch_sales_data')
    def test_generate_sales_summary_success(self, mock_fetch_sales_data, mock_logging):
        # Arrange
        mock_fetch_sales_data.return_value = [{'id': 1, 'amount': 100}, {'id': 2, 'amount': 200}]
        
        # Act
        result = generate_sales_summary()
        
        # Assert
        self.assertEqual(result['status'], 'success')
        self.assertEqual(result['rows_processed'], 2)
        mock_logging.info.assert_called_with('Sales summary generated successfully: 2 rows processed.')

    @patch('src.sales_summary.logging')
    @patch('src.sales_summary.fetch_sales_data')
    def test_generate_sales_summary_no_data(self, mock_fetch_sales_data, mock_logging):
        # Arrange
        mock_fetch_sales_data.return_value = []
        
        # Act
        result = generate_sales_summary()
        
        # Assert
        self.assertEqual(result['status'], 'success')
        self.assertEqual(result['rows_processed'], 0)
        mock_logging.info.assert_called_with('No sales data found.')

    @patch('src.sales_summary.logging')
    @patch('src.sales_summary.fetch_sales_data')
    def test_generate_sales_summary_failure(self, mock_fetch_sales_data, mock_logging):
        # Arrange
        mock_fetch_sales_data.side_effect = Exception("Database connection error")
        
        # Act
        result = generate_sales_summary()
        
        # Assert
        self.assertEqual(result['status'], 'error')
        self.assertEqual(result['error'], "Database connection error")
        mock_logging.error.assert_called_with('Failed to generate sales summary: Database connection error')

if __name__ == '__main__':
    unittest.main()