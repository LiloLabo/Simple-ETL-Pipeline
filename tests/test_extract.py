import pytest
import pandas as pd
import sys
import os
from unittest.mock import patch, MagicMock

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from utils.extract import scrape_page, extract_all_data


class TestScrapePage:
    """Tests for scrape_page function."""
    
    def test_scrape_page_returns_list(self):
        """Test that scrape_page returns a list."""
        result = scrape_page(1)
        assert isinstance(result, list)
    
    def test_scrape_page_handles_invalid_page(self):
        """Test that scrape_page handles invalid page gracefully."""
        result = scrape_page(99999)
        assert isinstance(result, list)
        assert len(result) == 0
    
    def test_scrape_page_handles_network_error(self):
        """Test that scrape_page handles network errors gracefully."""
        with patch('utils.extract.requests.get') as mock_get:
            mock_get.side_effect = Exception("Network error")
            result = scrape_page(1)
            assert isinstance(result, list)
            assert len(result) == 0


class TestExtractAllData:
    """Tests for extract_all_data function."""
    
    @patch('utils.extract.scrape_page')
    def test_extract_all_data_returns_dataframe(self, mock_scrape):
        """Test that extract_all_data returns a DataFrame."""
        mock_scrape.return_value = []
        result = extract_all_data(pages=1)
        assert isinstance(result, pd.DataFrame)
    
    @patch('utils.extract.scrape_page')
    def test_extract_all_data_has_timestamp_column(self, mock_scrape):
        """Test that DataFrame has timestamp column."""
        mock_scrape.return_value = [
            {"Title": "Test", "Price": 10.0, "Rating": 4.5, "Colors": 3, "Size": "S", "Gender": "Male"}
        ]
        result = extract_all_data(pages=1)
        assert "timestamp" in result.columns
    
    @patch('utils.extract.scrape_page')
    def test_extract_all_data_has_required_columns(self, mock_scrape):
        """Test that DataFrame has all required columns."""
        mock_scrape.return_value = [
            {"Title": "Test", "Price": 10.0, "Rating": 4.5, "Colors": 3, "Size": "S", "Gender": "Male"}
        ]
        result = extract_all_data(pages=1)
        required_columns = ["Title", "Price", "Rating", "Colors", "Size", "Gender", "timestamp"]
        for col in required_columns:
            assert col in result.columns
    
    @patch('utils.extract.scrape_page')
    def test_extract_all_data_multiple_pages(self, mock_scrape):
        """Test extraction from multiple pages."""
        mock_scrape.return_value = [
            {"Title": "Test", "Price": 10.0, "Rating": 4.5, "Colors": 3, "Size": "S", "Gender": "Male"}
        ]
        result = extract_all_data(pages=3)
        assert len(result) == 3
    
    @patch('utils.extract.scrape_page')
    def test_extract_all_data_handles_errors(self, mock_scrape):
        """Test that function handles errors gracefully."""
        mock_scrape.return_value = []
        result = extract_all_data(pages=0)
        assert isinstance(result, pd.DataFrame)
    
    @patch('utils.extract.scrape_page')
    def test_extract_all_data_timestamp_consistency(self, mock_scrape):
        """Test that all rows have the same timestamp."""
        mock_scrape.return_value = [
            {"Title": "Test1", "Price": 10.0, "Rating": 4.5, "Colors": 3, "Size": "S", "Gender": "Male"},
            {"Title": "Test2", "Price": 20.0, "Rating": 3.5, "Colors": 5, "Size": "M", "Gender": "Female"}
        ]
        result = extract_all_data(pages=5)
        timestamps = result["timestamp"].unique()
        assert len(timestamps) == 1
