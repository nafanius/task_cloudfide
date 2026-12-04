import pandas as pd
from solution import add_virtual_column


def clean_sales_data(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    # 1. Remove duplicate header row (where Region == 'Region')
    df = df[df['Region'] != 'Region'].copy()

    # 2. Remove TOTAL row (where Order ID == 'TOTAL')
    df = df[df['Order ID'] != 'TOTAL'].copy()

    # 3. Strip whitespace from column names
    df.columns = df.columns.str.strip()

    # 3b. Replace spaces in column names with underscores for add_virtual_column compatibility
    df.columns = df.columns.str.replace(' ', '_', regex=False)

    # 4. Normalize Region: strip whitespace, title case
    df['Region'] = df['Region'].astype(str).str.strip().str.title()
    # Handle NaN region (should not happen after removing TOTAL, but just in case)
    df = df[df['Region'] != 'Nan'].copy()

    # 5. Clean Quantity: remove spaces, convert to numeric, take absolute value
    df['Quantity'] = df['Quantity'].astype(str).str.replace(' ', '', regex=False)
    df['Quantity'] = pd.to_numeric(df['Quantity'], errors='coerce')
    df['Quantity'] = df['Quantity'].abs().astype('Int64')

    # 6. Clean Unit_Price: replace comma with dot, convert to numeric
    df['Unit_Price'] = df['Unit_Price'].astype(str).str.replace(',', '.', regex=False)
    df['Unit_Price'] = pd.to_numeric(df['Unit_Price'], errors='coerce')

    # Impute missing Unit_Price with median price for that product
    product_medians = df.groupby('Product')['Unit_Price'].transform('median')
    df['Unit_Price'] = df['Unit_Price'].fillna(product_medians)

    # 7. Clean Discount: replace comma with dot (if any), convert to numeric, fill NaN with 0
    df['Discount'] = df['Discount'].astype(str).str.replace(',', '.', regex=False)
    df['Discount'] = pd.to_numeric(df['Discount'], errors='coerce')
    df['Discount'] = df['Discount'].fillna(0)

    # 8. Parse Order_Date
    df['Order_Date'] = pd.to_datetime(df['Order_Date'], errors='coerce')

    # 9. Remove duplicate Order_IDs (keep first occurrence)
    df = df.drop_duplicates(subset=['Order_ID'], keep='first')

    # 10. Drop rows where critical fields are still NaN
    df = df.dropna(subset=['Region', 'Product', 'Quantity', 'Unit_Price'])

    return df


def main():
    # Read the raw data
    df = pd.read_csv('sales.csv')

    # Clean the data
    df_clean = clean_sales_data(df)

    # Add revenue column using add_virtual_column
    # revenue = Quantity * Unit_Price - Discount
    df_with_revenue = add_virtual_column(df_clean, "Quantity * Unit_Price - Discount", "revenue")

    if df_with_revenue.empty:
        raise ValueError("Failed to add revenue column - invalid expression or column names")

    # Calculate total revenue by region
    revenue_by_region = df_with_revenue.groupby('Region')['revenue'].sum().reset_index()
    revenue_by_region.columns = ['Region', 'Total_Revenue']
    revenue_by_region = revenue_by_region.sort_values('Total_Revenue', ascending=False)

    # Write output
    revenue_by_region.to_csv('revenue_by_region.csv', index=False)

    print(f"Processed {len(df_clean)} rows")
    print(f"Revenue by region:")
    print(revenue_by_region.to_string(index=False))


if __name__ == '__main__':
    main()