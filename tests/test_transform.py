import pytest
import pandas as pd
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from utils.transform import (
    convert_price_to_rupiah,
    clean_rating,
    clean_colors,
    clean_size,
    clean_gender,
    remove_invalid_titles,
    remove_duplicates,
    remove_nulls,
    transform_data
)


@pytest.fixture
def sample_df():
    """Create a sample DataFrame for testing."""
    return pd.DataFrame({
        "Title": ["Product 1", "Product 2", "Product 3", "Unknown Product", "dos-test.jpeg"],
        "Price": [10.0, 20.0, None, 30.0, 40.0],
        "Rating": [4.5, "4.8 / 5", "Invalid Rating", 3.5, None],
        "Colors": ["3 Colors", "5 Colors", 2, "4 Colors", None],
        "Size": ["Size: S", "Size: M", "L", None, "Size: XL"],
        "Gender": ["Gender: Male", "Gender: Female", "Male", None, "Gender: Unisex"],
        "timestamp": ["2024-01-01T00:00:00"] * 5
    })


@pytest.fixture
def clean_df():
    """Create a cleaned DataFrame for testing."""
    return pd.DataFrame({
        "Title": ["Product 1", "Product 2"],
        "Price": [160000.0, 320000.0],
        "Rating": [4.5, 4.8],
        "Colors": [3, 5],
        "Size": ["S", "M"],
        "Gender": ["Male", "Female"],
        "timestamp": ["2024-01-01T00:00:00"] * 2
    })


class TestConvertPriceToRupiah:
    """Tests for convert_price_to_rupiah function."""
    
    def test_converts_usd_to_idr(self):
        """Test that prices are converted correctly."""
        df = pd.DataFrame({"Price": [1.0, 2.0, 10.0]})
        result = convert_price_to_rupiah(df)
        assert result["Price"].tolist() == [16000.0, 32000.0, 160000.0]
    
    def test_handles_null_prices(self):
        """Test that null prices are handled."""
        df = pd.DataFrame({"Price": [10.0, None, 5.0]})
        result = convert_price_to_rupiah(df)
        assert pd.isna(result["Price"].iloc[1])
    
    def test_handles_non_numeric_prices(self):
        """Test that non-numeric prices don't crash."""
        df = pd.DataFrame({"Price": [10.0, "invalid", None]})
        result = convert_price_to_rupiah(df)
        assert len(result) == 3


class TestCleanRating:
    """Tests for clean_rating function."""
    
    def test_rating_to_float(self):
        """Test that ratings are converted to float."""
        df = pd.DataFrame({"Rating": [4.5, 3.0, 5.0]})
        result = clean_rating(df)
        assert result["Rating"].dtype == float
    
    def test_handles_invalid_rating(self):
        """Test that invalid ratings become None."""
        df = pd.DataFrame({"Rating": ["Invalid Rating", "N/A", None]})
        result = clean_rating(df)
        assert result["Rating"].isna().all()
    
    def test_handles_rating_with_slash(self):
        """Test that ratings with slash notation are parsed."""
        df = pd.DataFrame({"Rating": ["4.8 / 5", "3.5 / 5"]})
        result = clean_rating(df)
        assert result["Rating"].tolist() == [4.8, 3.5]


class TestCleanColors:
    """Tests for clean_colors function."""
    
    def test_extracts_number_from_colors(self):
        """Test that numbers are extracted from 'X Colors' format."""
        df = pd.DataFrame({"Colors": ["3 Colors", "5 Colors", "10 Colors"]})
        result = clean_colors(df)
        assert result["Colors"].tolist() == [3, 5, 10]
    
    def test_handles_numeric_colors(self):
        """Test that numeric colors remain as integers."""
        df = pd.DataFrame({"Colors": [3, 5, 10]})
        result = clean_colors(df)
        assert result["Colors"].tolist() == [3, 5, 10]
    
    def test_handles_null_colors(self):
        """Test that null colors remain null."""
        df = pd.DataFrame({"Colors": [3, None, 5]})
        result = clean_colors(df)
        assert pd.isna(result["Colors"].iloc[1])


class TestCleanSize:
    """Tests for clean_size function."""
    
    def test_removes_size_prefix(self):
        """Test that 'Size: ' prefix is removed."""
        df = pd.DataFrame({"Size": ["Size: S", "Size: M", "Size: L"]})
        result = clean_size(df)
        assert result["Size"].tolist() == ["S", "M", "L"]
    
    def test_handles_clean_sizes(self):
        """Test that clean sizes remain unchanged."""
        df = pd.DataFrame({"Size": ["S", "M", "L", "XL"]})
        result = clean_size(df)
        assert result["Size"].tolist() == ["S", "M", "L", "XL"]
    
    def test_handles_null_sizes(self):
        """Test that null sizes remain null."""
        df = pd.DataFrame({"Size": ["S", None, "M"]})
        result = clean_size(df)
        assert pd.isna(result["Size"].iloc[1])


class TestCleanGender:
    """Tests for clean_gender function."""
    
    def test_removes_gender_prefix(self):
        """Test that 'Gender: ' prefix is removed."""
        df = pd.DataFrame({"Gender": ["Gender: Male", "Gender: Female", "Gender: Unisex"]})
        result = clean_gender(df)
        assert result["Gender"].tolist() == ["Male", "Female", "Unisex"]
    
    def test_handles_clean_genders(self):
        """Test that clean genders remain unchanged."""
        df = pd.DataFrame({"Gender": ["Male", "Female", "Unisex"]})
        result = clean_gender(df)
        assert result["Gender"].tolist() == ["Male", "Female", "Unisex"]


class TestRemoveInvalidTitles:
    """Tests for remove_invalid_titles function."""
    
    def test_removes_unknown_product(self):
        """Test that 'Unknown Product' is removed."""
        df = pd.DataFrame({"Title": ["Valid Product", "Unknown Product", "Another Valid"]})
        result = remove_invalid_titles(df)
        assert len(result) == 2
        assert "Unknown Product" not in result["Title"].values
    
    def test_removes_image_filenames(self):
        """Test that image filenames are removed."""
        df = pd.DataFrame({
            "Title": ["Valid Product", "dos-ff49debf431979b27a4a210c5faf325220250212132919.jpeg"]
        })
        result = remove_invalid_titles(df)
        assert len(result) == 1
    
    def test_keeps_valid_titles(self):
        """Test that valid titles are kept."""
        df = pd.DataFrame({"Title": ["Product A", "Product B", "Product C"]})
        result = remove_invalid_titles(df)
        assert len(result) == 3


class TestRemoveDuplicates:
    """Tests for remove_duplicates function."""
    
    def test_removes_duplicate_rows(self):
        """Test that duplicate rows are removed."""
        df = pd.DataFrame({
            "Title": ["Product 1", "Product 2", "Product 1"],
            "Price": [10.0, 20.0, 10.0]
        })
        result = remove_duplicates(df)
        assert len(result) == 2
    
    def test_handles_no_duplicates(self):
        """Test that DataFrames without duplicates are unchanged."""
        df = pd.DataFrame({
            "Title": ["Product 1", "Product 2", "Product 3"]
        })
        result = remove_duplicates(df)
        assert len(result) == 3


class TestRemoveNulls:
    """Tests for remove_nulls function."""
    
    def test_removes_rows_with_nulls(self):
        """Test that rows with null values are removed."""
        df = pd.DataFrame({
            "Title": ["Product 1", None, "Product 3"],
            "Price": [10.0, 20.0, None]
        })
        result = remove_nulls(df)
        assert len(result) == 1
        assert result["Title"].iloc[0] == "Product 1"
    
    def test_handles_no_nulls(self):
        """Test that DataFrames without nulls are unchanged."""
        df = pd.DataFrame({
            "Title": ["Product 1", "Product 2"],
            "Price": [10.0, 20.0]
        })
        result = remove_nulls(df)
        assert len(result) == 2


class TestTransformData:
    """Tests for the main transform_data function."""
    
    def test_transform_data_returns_dataframe(self):
        """Test that transform_data returns a DataFrame."""
        df = pd.DataFrame({
            "Title": ["Product 1"],
            "Price": [10.0],
            "Rating": [4.5],
            "Colors": [3],
            "Size": ["S"],
            "Gender": ["Male"],
            "timestamp": ["2024-01-01"]
        })
        result = transform_data(df)
        assert isinstance(result, pd.DataFrame)
    
    def test_transform_data_cleans_all_columns(self):
        """Test that transform_data cleans all columns properly."""
        df = pd.DataFrame({
            "Title": ["Product 1", "Product 2"],
            "Price": [10.0, 20.0],
            "Rating": [4.5, 3.5],
            "Colors": ["3 Colors", "5 Colors"],
            "Size": ["Size: S", "Size: M"],
            "Gender": ["Gender: Male", "Gender: Female"],
            "timestamp": ["2024-01-01T00:00:00"] * 2
        })
        result = transform_data(df)
        
        assert result["Price"].dtype == float
        assert result["Rating"].dtype == float
        assert result["Colors"].dtype in [int, 'int64']
        
        assert "Size:" not in result["Size"].values
        assert "Gender:" not in result["Gender"].values
    
    def test_transform_data_removes_duplicates(self):
        """Test that transform_data removes duplicates."""
        df = pd.DataFrame({
            "Title": ["Product 1", "Product 1", "Product 2"],
            "Price": [10.0, 10.0, 20.0],
            "Rating": [4.5, 4.5, 3.5],
            "Colors": [3, 3, 5],
            "Size": ["S", "S", "M"],
            "Gender": ["Male", "Male", "Female"],
            "timestamp": ["2024-01-01"] * 3
        })
        result = transform_data(df)
        assert len(result) == 2
    
    def test_transform_data_removes_nulls(self):
        """Test that transform_data removes null values."""
        df = pd.DataFrame({
            "Title": ["Product 1", None, "Product 3"],
            "Price": [10.0, 20.0, None],
            "Rating": [4.5, 3.5, None],
            "Colors": [3, 5, None],
            "Size": ["S", "M", None],
            "Gender": ["Male", "Female", None],
            "timestamp": ["2024-01-01"] * 3
        })
        result = transform_data(df)
        assert len(result) == 1
        assert result["Title"].iloc[0] == "Product 1"
