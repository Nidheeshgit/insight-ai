import pandas as pd
import io

def load_csv(file):

    contents = file.file.read()

    df = pd.read_csv(io.BytesIO(contents))

    if df.empty:
        raise ValueError("CSV file is empty")

    return df