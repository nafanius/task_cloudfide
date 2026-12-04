import pandas as pd
import pytest

from solution import add_virtual_column


class TestAddVirtualColumn:
    def test_sum_of_two_columns(self):
        df = pd.DataFrame([[1, 1]] * 2, columns=["label_one", "label_two"])
        df_expected = pd.DataFrame([[1, 1, 2]] * 2, columns=["label_one", "label_two", "label_three"])
        df_result = add_virtual_column(df, "label_one+label_two", "label_three")
        assert df_result.equals(df_expected), f"The function should sum the columns: label_one and label_two.\n\nResult:\n\n{df_result}\n\nExpected:\n\n{df_expected}"

    def test_multiplication_of_two_columns(self):
        df = pd.DataFrame([[1, 1]] * 2, columns=["label_one", "label_two"])
        df_expected = pd.DataFrame([[1, 1, 1]] * 2, columns=["label_one", "label_two", "label_three"])
        df_result = add_virtual_column(df, "label_one * label_two", "label_three")
        assert df_result.equals(df_expected), f"The function should multiply the columns: label_one and label_two.\n\nResult:\n\n{df_result}\n\nExpected:\n\n{df_expected}"

    def test_subtraction_of_two_columns(self):
        df = pd.DataFrame([[1, 1]] * 2, columns=["label_one", "label_two"])
        df_expected = pd.DataFrame([[1, 1, 0]] * 2, columns=["label_one", "label_two", "label_three"])
        df_result = add_virtual_column(df, "label_one - label_two", "label_three")
        assert df_result.equals(df_expected), f"The function should subtract the columns: label_one and label_two.\n\nResult:\n\n{df_result}\n\nExpected:\n\n{df_expected}"

    def test_empty_result_when_invalid_new_column(self):
        df = pd.DataFrame([[1, 2]] * 3, columns=["label_one", "label_two"])
        df_result = add_virtual_column(df, "label_one + label_two", "label3")
        assert df_result.empty, f"Should return an empty df when the \"new_column\" is invalid.\n\nResult:\n\n{df_result}\n\nExpected:\n\nEmpty df"

    def test_empty_result_when_invalid_role_characters(self):
        df = pd.DataFrame([[1, 1]] * 2, columns=["label_one", "label_two"])
        df_result = add_virtual_column(df, "label&one + label_two", "label_three")
        assert df_result.empty, f"Should return an empty df when the role has invalid character: '&'.\n\nResult:\n\n{df_result}\n\nExpected:\n\nEmpty df"

    def test_empty_result_when_column_not_in_df(self):
        df = pd.DataFrame([[1, 1]] * 2, columns=["label_one", "label_two"])
        df_result = add_virtual_column(df, "label_five + label_two", "label_three")
        assert df_result.empty, f"Should return an empty df when the role has a column which isn't in the df: 'label_five'.\n\nResult:\n\n{df_result}\n\nExpected:\n\nEmpty df"

    def test_extra_spaces_in_role(self):
        df = pd.DataFrame([[1, 1]] * 2, columns=["label_one", "label_two"])
        df_expected = pd.DataFrame([[1, 1, 2]] * 2, columns=["label_one", "label_two", "label_three"])
        df_result = add_virtual_column(df, "label_one + label_two ", "label_three")
        assert df_result.equals(df_expected), f"Should work when the role has spaces between the operation and the column.\n\nResult:\n\n{df_result}\n\nExpected:\n\n{df_expected}"
        df_result = add_virtual_column(df, "  label_one + label_two ", "label_three")
        assert df_result.equals(df_expected), f"Should work when the role has extra spaces in the start/end.\n\nResult:\n\n{df_result}\n\nExpected:\n\n{df_expected}"

    def test_complex_expression(self):
        df = pd.DataFrame({"a": [2, 3], "b": [4, 5], "c": [1, 2]})
        df_expected = pd.DataFrame({"a": [2, 3], "b": [4, 5], "c": [1, 2], "result": [2*4-1, 3*5-2]})
        df_result = add_virtual_column(df, "a * b - c", "result")
        assert df_result.equals(df_expected)

    def test_original_dataframe_unchanged(self):
        df = pd.DataFrame({"a": [1, 2], "b": [3, 4]})
        df_original = df.copy()
        add_virtual_column(df, "a + b", "c")
        assert df.equals(df_original), "Original dataframe should not be modified"

    def test_empty_dataframe(self):
        df = pd.DataFrame(columns=["a", "b"])
        df_result = add_virtual_column(df, "a + b", "c")
        assert df_result.empty or len(df_result) == 0

    def test_case_sensitive_column_names(self):
        df = pd.DataFrame({"A": [1], "b": [2]})
        df_result = add_virtual_column(df, "A + b", "c")
        assert not df_result.empty
        assert df_result["c"].iloc[0] == 3


class TestPipeline:
    def test_pipeline_output_exists(self):
        import os
        assert os.path.exists("revenue_by_region.csv"), "Output file should exist"

    def test_pipeline_output_format(self):
        df = pd.read_csv("revenue_by_region.csv")
        assert list(df.columns) == ["Region", "Total_Revenue"], "Columns should be Region and Total_Revenue"
        assert len(df) == 5, "Should have 5 regions"
        assert df["Total_Revenue"].notna().all(), "No NaN values in revenue"
        assert (df["Total_Revenue"] > 0).all(), "All revenues should be positive"

    def test_pipeline_regions(self):
        df = pd.read_csv("revenue_by_region.csv")
        regions = set(df["Region"].tolist())
        expected_regions = {"North", "South", "East", "West", "Central"}
        assert regions == expected_regions, f"Regions should match: {regions} vs {expected_regions}"

    def test_pipeline_revenue_calculation(self):
        # Spot check: manually verify one region's revenue
        raw = pd.read_csv("sales.csv")
        # Clean similar to pipeline
        raw = raw[raw['Region'] != 'Region'].copy()
        raw = raw[raw['Order ID'] != 'TOTAL'].copy()
        raw.columns = raw.columns.str.strip().str.replace(' ', '_', regex=False)
        raw['Region'] = raw['Region'].astype(str).str.strip().str.title()
        raw = raw[raw['Region'] != 'Nan'].copy()
        raw['Quantity'] = raw['Quantity'].astype(str).str.replace(' ', '', regex=False)
        raw['Quantity'] = pd.to_numeric(raw['Quantity'], errors='coerce').abs().astype('Int64')
        raw['Unit_Price'] = raw['Unit_Price'].astype(str).str.replace(',', '.', regex=False)
        raw['Unit_Price'] = pd.to_numeric(raw['Unit_Price'], errors='coerce')
        product_medians = raw.groupby('Product')['Unit_Price'].transform('median')
        raw['Unit_Price'] = raw['Unit_Price'].fillna(product_medians)
        raw['Discount'] = raw['Discount'].astype(str).str.replace(',', '.', regex=False)
        raw['Discount'] = pd.to_numeric(raw['Discount'], errors='coerce').fillna(0)
        raw = raw.drop_duplicates(subset=['Order_ID'], keep='first')
        raw = raw.dropna(subset=['Region', 'Product', 'Quantity', 'Unit_Price'])
        raw['revenue'] = raw['Quantity'] * raw['Unit_Price'] - raw['Discount']
        
        north_revenue = raw[raw['Region'] == 'North']['revenue'].sum()
        
        output = pd.read_csv("revenue_by_region.csv")
        north_output = output[output['Region'] == 'North']['Total_Revenue'].iloc[0]
        
        assert abs(north_revenue - north_output) < 0.01, f"North revenue mismatch: {north_revenue} vs {north_output}"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])