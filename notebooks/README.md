# Exploratory Data Analysis (EDA) Notebooks

This directory contains comprehensive EDA scripts for all health and nutrition datasets.

## Files

- `eda_utils.py` - Core EDA utility functions (reusable across all datasets)
- `eda_diabetes.py` - EDA for Diabetes Prediction Dataset
- `eda_kidney.py` - EDA for Kidney Disease Dataset
- `eda_obesity.py` - EDA for Obesity Prediction Dataset
- `eda_food.py` - EDA for Indian Food Nutrition Dataset
- `run_all_eda.py` - Master script to run EDA for all datasets

## EDA Features

Each EDA script includes:

1. **Basic Information** - Dataset shape, column names, data types, memory usage
2. **Missing Values Analysis** - Count, percentage, visualization (bar plot + heatmap)
3. **Distribution Analysis** - Histograms with mean/median lines, skewness statistics
4. **Boxplot Analysis** - Outlier detection for all numeric columns
5. **Correlation Heatmap** - Correlation matrix with visualization, highly correlated pairs
6. **Class Distribution** - Bar chart and pie chart for target variable (if specified)
7. **Outlier Detection** - IQR and Z-score methods with percentage summary
8. **Statistical Summary** - Comprehensive statistics for numeric and categorical columns

## Usage

### Run EDA for a single dataset

```bash
# Diabetes Dataset
python notebooks/eda_diabetes.py

# Kidney Disease Dataset
python notebooks/eda_kidney.py

# Obesity Dataset
python notebooks/eda_obesity.py

# Indian Food Nutrition Dataset
python notebooks/eda_food.py
```

### Run EDA for all datasets at once

```bash
python notebooks/run_all_eda.py
```

## Output

All EDA scripts generate:
- Console output with detailed statistics and analysis
- PNG visualizations saved in the `notebooks/` directory:
  - `{dataset_name}_missing_values.png`
  - `{dataset_name}_distributions.png`
  - `{dataset_name}_boxplots.png`
  - `{dataset_name}_correlation.png`
  - `{dataset_name}_class_distribution.png`
  - `{dataset_name}_outliers.png`

## Customization

### Modify target column

Edit the target column in each specific EDA script:

```python
# In eda_diabetes.py
comprehensive_eda(df, dataset_name="Diabetes Dataset", target_column="disease")
```

### Adjust visualization parameters

Modify parameters in `eda_utils.py`:
- Figure sizes
- Color schemes
- Outlier thresholds (IQR multiplier, Z-score threshold)
- Bin counts for histograms

## Dependencies

Required packages (install via requirements.txt):
- pandas
- numpy
- matplotlib
- seaborn
- scipy
- openpyxl (for Excel files)

## Notes

- All visualizations are saved as high-resolution PNG (300 DPI)
- Scripts handle both CSV and Excel file formats
- Automatic target column detection for Kidney, Obesity, and Food datasets
- Additional domain-specific analysis included for Food dataset (nutrition metrics)
