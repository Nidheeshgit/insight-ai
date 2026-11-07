import pandas as pd

from services.data_profiler import (
    profile_dataset,
    statistical_summary
)

from services.data_cleaner import (
    detect_missing_values,
    detect_duplicates,
    remove_duplicates
)

from services.analysis_service import (
    filter_data,
    sort_data,
    group_data,
    get_top_records
)


df = pd.DataFrame({
    "Region": ["South", "North", "West", "South", "West"],
    "Revenue": [50000, 20000, 60000, 15000, 30000]
})


print("\n1. DATASET PROFILE")
print(profile_dataset(df))

print("\n2. STATISTICAL SUMMARY")
print(statistical_summary(df))

print("\n3. MISSING VALUES")
print(detect_missing_values(df))

print("\n4. DUPLICATES")
print(detect_duplicates(df))

print("\n5. FILTER REVENUE ABOVE 30000")
print(filter_data(df, "Revenue", ">", 30000))

print("\n6. SORT BY REVENUE")
print(sort_data(df, "Revenue", ascending=False))

print("\n7. GROUP BY REGION")
print(group_data(df, "Region", "Revenue"))

print("\n8. TOP 3 REVENUE RECORDS")
print(get_top_records(df, "Revenue", 3))