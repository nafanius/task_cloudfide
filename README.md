# Sales Data Pipeline

This project processes raw sales data from `sales.csv`, cleans it, calculates revenue per order line, and aggregates total revenue by region.

## Setup

You can set up the project using either `pip` with `venv` or `uv`.

### Option 1: Using pip and venv

```bash
# Create virtual environment
python -m venv .venv

# Activate virtual environment
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install dependencies
pip install pandas pytest
```

### Option 2: Using uv (recommended)

```bash
# Install uv if it is not already installed
pip install uv

# Create virtual environment
uv venv

# Activate virtual environment
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install dependencies
uv pip install pandas pytest
```

Alternatively, install dependencies without activating the virtual environment:

```bash
uv venv
uv pip install --python .venv/bin/python pandas pytest
```

On Windows, use `.venv\Scripts\python.exe` instead of `.venv/bin/python`.

## Running the Pipeline

After activating the virtual environment, run:

```bash
python pipeline.py
```

This reads `sales.csv`, cleans the data, adds a `revenue` column (`quantity × unit price − discount`), and writes `revenue_by_region.csv` with total revenue per region.

With `uv`, you can also run:

```bash
uv run pipeline.py
```

## Running Tests

Run all tests (Part 1 and Part 2):

```bash
python -m pytest test_all.py -v
```

Or run just the original Part 1 tests:

```bash
python -m pytest "test_virtual_column 1.py" -v
```

With `uv`, use:

```bash
uv run pytest test_all.py -v
```

Or:

```bash
uv run pytest "test_virtual_column 1.py" -v
```

## Assumptions

1. **Negative quantities** are treated as data entry errors and converted to positive values (absolute value taken).
2. **Missing unit prices** are imputed using the median unit price for that product across all other rows.
3. **Missing discounts** are treated as zero (no discount).
4. **Duplicate Order IDs** (exact duplicate rows) are deduplicated by keeping the first occurrence.
5. **Region names** are normalized by stripping whitespace and applying title case (e.g., `" south "` → `"South"`, `"EAST"` → `"East"`).
6. **Quantities with embedded spaces** (e.g., `"1 762"`) have spaces removed before numeric conversion.
7. **Unit prices with comma decimal separators** (e.g., `"59,00"`) are converted to dot notation.
8. The **duplicate header row** (where Region = "Region") and **TOTAL summary row** (Order ID = "TOTAL") are removed.
9. The `add_virtual_column` function only supports column names with letters and underscores, so column names with spaces are converted to underscores (e.g., `"Unit Price"` → `"Unit_Price"`).
10. Rows with missing critical fields (Region, Product, Quantity, Unit_Price) after cleaning are dropped.

## Data Issues Found in `sales.csv`

| Issue | Rows Affected | Handling |
|-------|--------------|----------|
| Duplicate header row (Region = "Region") | 1 | Removed |
| TOTAL summary row (Order ID = "TOTAL") | 1 | Removed |
| Column name "Quantity " has trailing space | All (column header) | Stripped whitespace from all column names |
| Region names with inconsistent casing/whitespace | 17 rows | Normalized: strip + title case |
| Negative quantities | 6 | Converted to absolute value |
| Quantities with embedded spaces (e.g., "1 762") | 5 (incl. header/TOTAL) | Spaces removed before numeric conversion |
| Unit prices with comma decimal separator | 7 | Comma replaced with dot |
| Missing unit prices | 4 (excl. TOTAL) | Imputed with product median price |
| Missing discounts (NaN) | 963 | Filled with 0 |
| Duplicate Order IDs (exact duplicate rows) | 5 pairs (10 rows) | Kept first occurrence, dropped duplicates |
| Column names with spaces (Unit Price, Order ID, Order Date) | All (column headers) | Spaces replaced with underscores for `add_virtual_column` compatibility |

### Detailed Issue Breakdown

**Region Normalization (17 rows):**
- `" South"` (2 rows) → `"South"`
- `" North"` (1 row) → `"North"`
- `"west  "` (1 row) → `"West"`
- `"Central "` (1 row) → `"Central"`
- `"south  "` (1 row) → `"South"`
- `"West "` (1 row) → `"West"`
- `"east  "` (1 row) → `"East"`
- `"EAST"` (2 rows) → `"East"`
- `"north"` (1 row) → `"North"`
- `"south"` (2 rows) → `"South"`
- `"west"` (1 row) → `"West"`
- `"central"` (1 row) → `"Central"`

**Negative Quantities (6 rows):**
- SO-10421: -2 → 2
- SO-10515: -4 → 4
- SO-10779: -5 → 5
- SO-11011: -3 → 3
- SO-11289: -3 → 3
- SO-11445: -2 → 2

**Quantities with Embedded Spaces (4 data rows + header/TOTAL):**
- SO-10251: "1 762" → 1762
- SO-10734: "1 745" → 1745
- SO-11088: "1 371" → 1371
- SO-11312: "1 427" → 1427

**Unit Prices with Comma Decimal Separator (7 rows):**
- SO-10137: "59,00" → 59.00
- SO-10402: "39,90" → 39.90
- SO-10688: "39,90" → 39.90
- SO-10911: "29,50" → 29.50
- SO-11203: "249,00" → 249.00
- SO-11377: "89,00" → 89.00
- SO-11460: "21,00" → 21.00

**Missing Unit Prices (4 rows, imputed with product median):**
- SO-10610: Printer paper → 21.00
- SO-11099: Printer paper → 21.00
- SO-11350: Keyboard → 89.00
- SO-11477: Keyboard → 89.00

**Duplicate Order IDs (5 pairs, exact duplicates):**
- SO-10305 (2 rows)
- SO-10822 (2 rows)
- SO-10966 (2 rows)
- SO-11240 (2 rows)
- SO-11405 (2 rows)

## Output

The pipeline produces `revenue_by_region.csv` with the following structure:

```csv
Region,Total_Revenue
North,666057.12
Central,516421.67
South,504036.04
West,443338.29
East,442219.91
```

## Project Structure

- `solution.py` — Contains the `add_virtual_column` function (Part 1)
- `pipeline.py` — Data cleaning and processing pipeline (Part 2)
- `sales.csv` — Raw input data
- `revenue_by_region.csv` — Output file (generated by the pipeline)
- `test_all.py` — Comprehensive tests for Part 1 and Part 2
- `test_virtual_column 1.py` — Original Part 1 tests
- `README.md` — Project documentation
