
import pandas as pd

from services.anomaly_detector import (
    detect_iqr_anomalies,
    detect_zscore_anomalies,
    explain_anomalies
)

df = pd.DataFrame({
    "Product": [
        "A", "B", "C", "D", "E",
        "F", "G", "H", "I", "J"
    ],
    "Sales": [
        100, 110, 105, 115, 95,
        108, 102, 112, 107, 1000
    ]
})

print("\n1. IQR ANOMALY DETECTION")

iqr_result = detect_iqr_anomalies(df, "Sales")

print(iqr_result)
print(explain_anomalies(iqr_result))


print("\n2. Z-SCORE ANOMALY DETECTION")

z_result = detect_zscore_anomalies(
    df,
    "Sales",
    threshold=2
)

print(z_result)
print(explain_anomalies(z_result))
