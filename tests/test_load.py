import pytest
import pandas as pd
import os
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from utils.load import load_to_csv, load_data


@pytest.fixture
def sample_df():
    """Create a sample DataFrame for testing."""
    return pd.DataFrame({
        "Title": ["Product 1", "Product 2", "Product 3"],
        "Price": [160000.0, 320000.0, 480000.0],
        "Rating": [4.5, 4.8, 3.5],
        "Colors": [3, 5, 2],
        "Size": ["S", "M", "L"],
        "Gender": ["Male", "Female", "Unisex"],
        "timestamp": ["2024-01-01T00:00:00"] * 3
    })


class TestLoadToCSV:
    """Tests for load_to_csv function."""
    
    def test_load_to_csv_creates_file(self, sample_df):
        """Test that load_to_csv creates a CSV file."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False) as f:
            temp_path = f.name
        
        try:
            result = load_to_csv(sample_df, temp_path)
            assert result is True
            assert os.path.exists(temp_path)
        finally:
            if os.path.exists(temp_path):
                os.remove(temp_path)
    
    def test_load_to_csv_contains_correct_data(self, sample_df):
        """Test that CSV file contains the correct data."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False) as f:
            temp_path = f.name
        
        try:
            load_to_csv(sample_df, temp_path)
            loaded_df = pd.read_csv(temp_path)
            
            assert len(loaded_df) == len(sample_df)
            assert list(loaded_df.columns) == list(sample_df.columns)
            assert loaded_df["Title"].tolist() == sample_df["Title"].tolist()
        finally:
            if os.path.exists(temp_path):
                os.remove(temp_path)
    
    def test_load_to_csv_overwrites_existing_file(self, sample_df):
        """Test that load_to_csv overwrites existing files."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False) as f:
            temp_path = f.name
        
        try:
            load_to_csv(sample_df, temp_path)
            load_to_csv(sample_df.head(1), temp_path)
            
            loaded_df = pd.read_csv(temp_path)
            assert len(loaded_df) == 1
        finally:
            if os.path.exists(temp_path):
                os.remove(temp_path)
    
    def test_load_to_csv_handles_empty_dataframe(self):
        """Test that load_to_csv handles empty DataFrame."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False) as f:
            temp_path = f.name
        
        try:
            empty_df = pd.DataFrame(columns=["Title", "Price"])
            result = load_to_csv(empty_df, temp_path)
            assert result is True
            assert os.path.exists(temp_path)
        finally:
            if os.path.exists(temp_path):
                os.remove(temp_path)
    
    def test_load_to_csv_preserves_data_types(self, sample_df):
        """Test that CSV preserves proper data types."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False) as f:
            temp_path = f.name
        
        try:
            load_to_csv(sample_df, temp_path)
            loaded_df = pd.read_csv(temp_path)
            
            assert loaded_df["Price"].dtype in [float, int]
            assert loaded_df["Rating"].dtype in [float, int]
            assert loaded_df["Colors"].dtype in [int, float]
        finally:
            if os.path.exists(temp_path):
                os.remove(temp_path)


class TestLoadData:
    """Tests for load_data function."""
    
    def test_load_data_calls_load_to_csv(self, sample_df, monkeypatch):
        """Test that load_data calls load_to_csv."""
        called = {"csv": False}
        
        def mock_load_csv(df, path):
            called["csv"] = True
            return True
        
        monkeypatch.setattr("utils.load.load_to_csv", mock_load_csv)
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False) as f:
            temp_path = f.name
        
        try:
            load_data(sample_df, csv_path=temp_path)
            assert called["csv"] is True
        finally:
            if os.path.exists(temp_path):
                os.remove(temp_path)
    
    def test_load_data_returns_true_on_success(self, sample_df):
        """Test that load_data returns True on successful load."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False) as f:
            temp_path = f.name
        
        try:
            result = load_data(sample_df, csv_path=temp_path)
            assert result is True
        finally:
            if os.path.exists(temp_path):
                os.remove(temp_path)
    
    def test_load_data_handles_missing_credentials(self, sample_df):
        """Test that load_data handles missing Google Sheets credentials gracefully."""
        result = load_data(sample_df, credentials_path="nonexistent.json")
        assert result is True
