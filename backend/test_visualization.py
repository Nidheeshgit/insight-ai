
import pandas as pd

from services.visualization_service import create_chart

df = pd.DataFrame({
    "Region": ["South", "North", "West", "South", "West"],
    "Revenue": [50000, 20000, 60000, 15000, 30000],
    "Customers": [100, 50, 120, 40, 80]
})

# 1. Bar chart
bar = create_chart(df, "bar", "Region", "Revenue")
bar.write_html("bar_chart.html")

# 2. Line chart
line = create_chart(df, "line", "Region", "Revenue")
line.write_html("line_chart.html")

# 3. Pie chart
pie = create_chart(df, "pie", "Region", "Revenue")
pie.write_html("pie_chart.html")

# 4. Scatter chart
scatter = create_chart(df, "scatter", "Customers", "Revenue")
scatter.write_html("scatter_chart.html")

print("All four charts generated successfully!")
