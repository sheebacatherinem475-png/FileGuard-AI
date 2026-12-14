
import pandas as pd

from core.visualizer import (
    generate_visualizations,
    generate_chart_insights,
    identify_chart_columns
)

# HR dataset
file_path = r"C:\Users\academytraining\Desktop\sheeba\HR\single sheet\HR-Employee-Attrition.csv"

# Load dataset
df = pd.read_csv(file_path)

print("\nGENERATING FILEGUARD AI VISUALIZATIONS...")
print("------------------------------------------")

# Identify useful columns
numerical_columns, categorical_columns = identify_chart_columns(df)

print("\nUSEFUL NUMERICAL COLUMNS:")
print(numerical_columns)

print("\nCATEGORICAL COLUMNS:")
print(categorical_columns)

# Generate charts
charts = generate_visualizations(df)

print("\nVISUALIZATION REPORT")
print("--------------------")

print("Total Rows:", len(df))
print("Total Columns:", len(df.columns))
print("Total Charts Generated:", len(charts))

for chart_name, figure in charts.items():

    print("\nChart:", chart_name)

    figure.show()

# Generate chart explanations
insights = generate_chart_insights(df, charts)

print("\nAI-READY CHART EXPLANATIONS")
print("--------------------------")

for insight in insights:
    print("-", insight)

print("\nVISUALIZATION TEST COMPLETED SUCCESSFULLY!")
