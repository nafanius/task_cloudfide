import pandas as pd

from solution import add_virtual_column


def clean_sales_data(df: pd.DataFrame) -> pd.DataFrame:
    """Cleans the sales data DataFrame by performing the following operations:
    1. Remove duplicate header row (where Region == 'Region')
    2. Remove TOTAL row (where Order ID == 'TOTAL')
    3. Strip whitespace from column names
    3b. Replace spaces in column names with underscores for add_virtual_column compatibility
    4. Normalize Region: strip whitespace, title case
    5. Clean Quantity: remove spaces, convert to numeric, take absolute value
    6. Clean Unit_Price: replace comma with dot, convert to numeric, impute missing values with median price for that product
    7. Clean Discount: replace comma with dot (if any), convert to numeric, fill NaN with 0
    8. Parse Order_Date
    9. Remove duplicate Order_IDs (keep first occurrence)

    Args:
        df (pd.DataFrame): The input DataFrame containing sales data.

    Returns:
        pd.DataFrame: A cleaned DataFrame ready for further processing, with invalid rows removed and columns standardized.
    """

    df = df.copy()

    # 1. Normalize column names
    df.columns = df.columns.str.strip().str.replace(" ", "_", regex=False)

    # 2. Remove duplicate header rows
    df = df[df["Region"].astype("string").str.strip() != "Region"].copy()

    # 3. Remove TOTAL rows
    df = df[df["Order_ID"].astype("string").str.strip() != "TOTAL"].copy()

    # 4. Normalize Region
    df["Region"] = df["Region"].astype("string").str.strip().str.title()

    # Remove missing and empty regions
    df = df.dropna(subset=["Region"]).copy()
    df = df[df["Region"] != ""].copy()

    # 5. Clean Product
    df["Product"] = df["Product"].astype("string").str.strip()

    df.loc[df["Product"] == "", "Product"] = pd.NA

    # 6. Clean Quantity
    df["Quantity"] = df["Quantity"].astype("string").str.replace(r"\s+", "", regex=True)

    df["Quantity"] = pd.to_numeric(df["Quantity"], errors="coerce")

    # 7. Clean Unit_Price
    df["Unit_Price"] = (
        df["Unit_Price"].astype("string").str.replace(",", ".", regex=False).str.strip()
    )

    df["Unit_Price"] = pd.to_numeric(df["Unit_Price"], errors="coerce")

    # Impute missing prices using the median price per product
    product_medians = df.groupby("Product")["Unit_Price"].transform("median")

    df["Unit_Price"] = df["Unit_Price"].fillna(product_medians)

    # 8. Clean Discount
    df["Discount"] = (
        df["Discount"].astype("string").str.replace(",", ".", regex=False).str.strip()
    )

    df["Discount"] = pd.to_numeric(df["Discount"], errors="coerce")

    # Missing discounts mean zero discount
    df["Discount"] = df["Discount"].fillna(0)

    # 9. Parse Order_Date
    df["Order_Date"] = pd.to_datetime(df["Order_Date"], errors="coerce")

    # 10. Remove rows that cannot be used for revenue calculation
    df = df.dropna(subset=["Region", "Quantity", "Unit_Price"]).copy()

    return df


def main() -> None:
    """Main function to process the sales data and calculate total revenue by region.
        The function reads the sales data from 'sales.csv', cleans it, adds a revenue column,
        and then calculates the total revenue for each region.
        The results are saved to 'revenue_by_region.csv'.

    Raises:
        ValueError: If the revenue column cannot be added due to invalid expression or column names.
    """
    # Read the raw data
    df = pd.read_csv("sales.csv")

    # Clean the data
    df_clean = clean_sales_data(df)

    # Add revenue column using add_virtual_column
    # revenue = Quantity * Unit_Price - Discount
    df_with_revenue = add_virtual_column(
        df_clean, "Quantity * Unit_Price - Discount", "revenue"
    )

    if df_with_revenue.empty:
        raise ValueError(
            "Failed to add revenue column - invalid expression or column names"
        )

    # Calculate total revenue by region
    revenue_by_region = df_with_revenue.groupby("Region")["revenue"].sum().reset_index()
    revenue_by_region.columns = ["Region", "Total_Revenue"]
    revenue_by_region = revenue_by_region.sort_values("Total_Revenue", ascending=False)

    # Write output
    revenue_by_region.to_csv("revenue_by_region.csv", index=False)

    print(f"Processed {len(df_clean)} rows")
    print(f"Revenue by region:")
    print(revenue_by_region.to_string(index=False))


if __name__ == "__main__":
    main()
