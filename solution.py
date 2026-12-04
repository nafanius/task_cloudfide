
import ast
import re

import pandas


def add_virtual_column(
    df: pandas.DataFrame,
    role: str,
    new_column: str,
) -> pandas.DataFrame:
    """
    Add a calculated column to a copy of the DataFrame.

    Supported operations:
        - Addition (+)
        - Subtraction (-)
        - Multiplication (*)

    Column names may contain only English letters and underscores.

    Returns an empty DataFrame if the expression or column names are invalid.
    """

    # Validate input types
    if not isinstance(df, pandas.DataFrame):
        return pandas.DataFrame()

    if not isinstance(role, str) or not isinstance(new_column, str):
        return pandas.DataFrame()

    # Validate all existing column names and the new column name
    valid_name = r'^[A-Za-z_]+$'

    if not re.fullmatch(valid_name, new_column):
        return pandas.DataFrame()

    if not all(
        isinstance(col, str) and re.fullmatch(valid_name, col)
        for col in df.columns
    ):
        return pandas.DataFrame()

    # Duplicate column names make expression evaluation ambiguous
    if not df.columns.is_unique:
        return pandas.DataFrame()

    # Remove unnecessary whitespace
    role = role.strip()

    if not role:
        return pandas.DataFrame()

    try:
        # Parse the mathematical expression
        tree = ast.parse(role, mode='eval')

        # Recursively validate and calculate the expression
        def evaluate(node):

            if isinstance(node, ast.Name):
                if node.id not in df.columns:
                    raise ValueError("Unknown column")

                return df[node.id]

            if isinstance(node, ast.BinOp):

                left = evaluate(node.left)
                right = evaluate(node.right)

                if isinstance(node.op, ast.Add):
                    return left + right

                if isinstance(node.op, ast.Sub):
                    return left - right

                if isinstance(node.op, ast.Mult):
                    return left * right

                raise ValueError("Unsupported operation")

            raise ValueError("Invalid expression")

        result = evaluate(tree.body)

        # Create a copy and add the calculated column
        result_df = df.copy()
        result_df[new_column] = result

        return result_df

    except Exception:
        return pandas.DataFrame()
