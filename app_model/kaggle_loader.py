from pathlib import Path
import pandas as pd

DATA = Path(__file__).resolve().parent.parent / "DATA"


def load_csv(filename, max_rows=500):
    """Load a CSV from DATA/ (return an empty DataFrame if it does not exist)."""
    clean_name = Path(filename)
    if clean_name.parts and clean_name.parts[0].lower() == "data":
        clean_name = Path(*clean_name.parts[1:])

    path = DATA / clean_name
    DATA.mkdir(exist_ok=True)
    if not path.exists():
        return pd.DataFrame()
    df = pd.read_csv(path)
    return df.head(max_rows).copy()


def find_column(df, keywords):
    """Return the first column name matching any keyword, or None."""
    for col in df.columns:
        name = col.lower()
        for word in keywords:
            if word in name:
                return col
    return None