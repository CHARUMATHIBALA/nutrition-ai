import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats
import warnings
warnings.filterwarnings('ignore')

# Set style
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (12, 8)


def comprehensive_eda(df, dataset_name="Dataset", target_column=None):
    """
    Perform comprehensive Exploratory Data Analysis
    
    Parameters:
    -----------
    df : pd.DataFrame
        Input dataset
    dataset_name : str
        Name of the dataset for titles
    target_column : str, optional
        Target column for classification analysis
    """
    
    print(f"\n{'='*60}")
    print(f"EXPLORATORY DATA ANALYSIS: {dataset_name}")
    print(f"{'='*60}\n")
    
    # 1. Basic Information
    print_basic_info(df, dataset_name)
    
    # 2. Missing Values Analysis
    analyze_missing_values(df, dataset_name)
    
    # 3. Distribution Analysis (Histograms)
    plot_distributions(df, dataset_name)
    
    # 4. Boxplots for outlier detection
    plot_boxplots(df, dataset_name)
    
    # 5. Correlation Analysis
    plot_correlation_heatmap(df, dataset_name)
    
    # 6. Class Distribution (if target column specified)
    if target_column:
        plot_class_distribution(df, target_column, dataset_name)
    
    # 7. Outlier Detection
    detect_outliers(df, dataset_name)
    
    # 8. Statistical Summary
    print_statistical_summary(df, dataset_name)
    
    print(f"\n{'='*60}")
    print(f"EDA COMPLETED FOR: {dataset_name}")
    print(f"{'='*60}\n")


def print_basic_info(df, dataset_name):
    """Print basic dataset information"""
    print(f"\n{'-'*60}")
    print(f"BASIC INFORMATION: {dataset_name}")
    print(f"{'-'*60}")
    print(f"Shape: {df.shape[0]} rows, {df.shape[1]} columns")
    print(f"\nColumn names:")
    for i, col in enumerate(df.columns, 1):
        print(f"  {i}. {col}")
    
    print(f"\nData types:")
    print(df.dtypes)
    
    print(f"\nMemory usage: {df.memory_usage(deep=True).sum() / 1024**2:.2f} MB")


def analyze_missing_values(df, dataset_name):
    """Analyze and visualize missing values"""
    print(f"\n{'-'*60}")
    print(f"MISSING VALUES ANALYSIS: {dataset_name}")
    print(f"{'-'*60}")
    
    missing = df.isnull().sum()
    missing_percent = (missing / len(df)) * 100
    
    missing_df = pd.DataFrame({
        'Missing Values': missing,
        'Percentage': missing_percent
    }).sort_values('Missing Values', ascending=False)
    
    print(missing_df[missing_df['Missing Values'] > 0])
    
    # Plot missing values
    if missing.sum() > 0:
        fig, axes = plt.subplots(1, 2, figsize=(15, 5))
        
        # Bar plot of missing values
        missing_df[missing_df['Missing Values'] > 0].plot(
            kind='bar', ax=axes[0], color='coral'
        )
        axes[0].set_title(f'Missing Values Count - {dataset_name}')
        axes[0].set_xlabel('Columns')
        axes[0].set_ylabel('Count')
        axes[0].tick_params(axis='x', rotation=45)
        
        # Heatmap of missing values
        sns.heatmap(df.isnull(), cbar=False, cmap='viridis', ax=axes[1])
        axes[1].set_title(f'Missing Values Heatmap - {dataset_name}')
        
        plt.tight_layout()
        plt.savefig(f'notebooks/{dataset_name.replace(" ", "_")}_missing_values.png', dpi=300, bbox_inches='tight')
        plt.show()
    else:
        print("No missing values found in the dataset.")


def plot_distributions(df, dataset_name):
    """Plot histograms for all numeric columns"""
    print(f"\n{'-'*60}")
    print(f"DISTRIBUTION ANALYSIS: {dataset_name}")
    print(f"{'-'*60}")
    
    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    
    if not numeric_cols:
        print("No numeric columns found for distribution analysis.")
        return
    
    n_cols = min(4, len(numeric_cols))
    n_rows = (len(numeric_cols) + n_cols - 1) // n_cols
    
    fig, axes = plt.subplots(n_rows, n_cols, figsize=(20, 5*n_rows))
    
    # Ensure axes is always a 2D array for consistent indexing
    if n_rows == 1 and n_cols == 1:
        axes = [[axes]]
    elif n_rows == 1:
        axes = [axes]
    elif n_cols == 1:
        axes = [[ax] for ax in axes]
    
    for i, col in enumerate(numeric_cols):
        row = i // n_cols
        col_idx = i % n_cols
        axes[row][col_idx].hist(df[col].dropna(), bins=30, color='steelblue', edgecolor='black', alpha=0.7)
        axes[row][col_idx].set_title(f'Distribution of {col}')
        axes[row][col_idx].set_xlabel(col)
        axes[row][col_idx].set_ylabel('Frequency')
        
        # Add statistics
        mean_val = df[col].mean()
        median_val = df[col].median()
        axes[row][col_idx].axvline(mean_val, color='red', linestyle='--', linewidth=2, label=f'Mean: {mean_val:.2f}')
        axes[row][col_idx].axvline(median_val, color='green', linestyle='--', linewidth=2, label=f'Median: {median_val:.2f}')
        axes[row][col_idx].legend()
    
    # Hide unused subplots
    for row_idx in range(n_rows):
        for col_idx in range(n_cols):
            if row_idx * n_cols + col_idx >= len(numeric_cols):
                axes[row_idx][col_idx].set_visible(False)
    
    plt.tight_layout()
    plt.savefig(f'notebooks/{dataset_name.replace(" ", "_")}_distributions.png', dpi=300, bbox_inches='tight')
    plt.show()
    
    # Print skewness
    print("\nSkewness of numeric columns:")
    skewness = df[numeric_cols].skew()
    print(skewness)


def plot_boxplots(df, dataset_name):
    """Plot boxplots for outlier detection"""
    print(f"\n{'-'*60}")
    print(f"BOXPLOT ANALYSIS (Outlier Detection): {dataset_name}")
    print(f"{'-'*60}")
    
    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    
    if not numeric_cols:
        print("No numeric columns found for boxplot analysis.")
        return
    
    n_cols = min(4, len(numeric_cols))
    n_rows = (len(numeric_cols) + n_cols - 1) // n_cols
    
    fig, axes = plt.subplots(n_rows, n_cols, figsize=(20, 5*n_rows))
    
    # Ensure axes is always a 2D array for consistent indexing
    if n_rows == 1 and n_cols == 1:
        axes = [[axes]]
    elif n_rows == 1:
        axes = [axes]
    elif n_cols == 1:
        axes = [[ax] for ax in axes]
    
    for i, col in enumerate(numeric_cols):
        row = i // n_cols
        col_idx = i % n_cols
        axes[row][col_idx].boxplot(df[col].dropna(), vert=True, patch_artist=True,
                       boxprops=dict(facecolor='lightblue', color='darkblue'),
                       medianprops=dict(color='red', linewidth=2))
        axes[row][col_idx].set_title(f'Boxplot of {col}')
        axes[row][col_idx].set_ylabel(col)
        axes[row][col_idx].grid(True, alpha=0.3)
    
    # Hide unused subplots
    for row_idx in range(n_rows):
        for col_idx in range(n_cols):
            if row_idx * n_cols + col_idx >= len(numeric_cols):
                axes[row_idx][col_idx].set_visible(False)
    
    plt.tight_layout()
    plt.savefig(f'notebooks/{dataset_name.replace(" ", "_")}_boxplots.png', dpi=300, bbox_inches='tight')
    plt.show()


def plot_correlation_heatmap(df, dataset_name):
    """Plot correlation heatmap for numeric columns"""
    print(f"\n{'-'*60}")
    print(f"CORRELATION ANALYSIS: {dataset_name}")
    print(f"{'-'*60}")
    
    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    
    if len(numeric_cols) < 2:
        print("Need at least 2 numeric columns for correlation analysis.")
        return
    
    correlation_matrix = df[numeric_cols].corr()
    
    print("Correlation Matrix:")
    print(correlation_matrix)
    
    # Plot heatmap
    plt.figure(figsize=(12, 10))
    sns.heatmap(correlation_matrix, annot=True, cmap='coolwarm', center=0,
                square=True, linewidths=1, cbar_kws={"shrink": 0.8},
                fmt='.2f', annot_kws={'size': 10})
    plt.title(f'Correlation Heatmap - {dataset_name}', fontsize=16, pad=20)
    plt.tight_layout()
    plt.savefig(f'notebooks/{dataset_name.replace(" ", "_")}_correlation.png', dpi=300, bbox_inches='tight')
    plt.show()
    
    # Find highly correlated pairs
    print("\nHighly correlated feature pairs (|correlation| > 0.7):")
    high_corr = []
    for i in range(len(correlation_matrix.columns)):
        for j in range(i+1, len(correlation_matrix.columns)):
            corr_val = correlation_matrix.iloc[i, j]
            if abs(corr_val) > 0.7:
                high_corr.append((correlation_matrix.columns[i], 
                                 correlation_matrix.columns[j], corr_val))
    
    if high_corr:
        for col1, col2, corr in high_corr:
            print(f"  {col1} <-> {col2}: {corr:.3f}")
    else:
        print("  No highly correlated pairs found.")


def plot_class_distribution(df, target_column, dataset_name):
    """Plot class distribution for target variable"""
    print(f"\n{'-'*60}")
    print(f"CLASS DISTRIBUTION: {dataset_name}")
    print(f"Target Column: {target_column}")
    print(f"{'-'*60}")
    
    class_counts = df[target_column].value_counts()
    class_percentages = (class_counts / len(df)) * 100
    
    print(f"Class counts:")
    print(class_counts)
    print(f"\nClass percentages:")
    print(class_percentages)
    
    # Plot bar chart
    fig, axes = plt.subplots(1, 2, figsize=(15, 5))
    
    # Bar plot
    class_counts.plot(kind='bar', ax=axes[0], color='steelblue', edgecolor='black')
    axes[0].set_title(f'Class Distribution - {dataset_name}')
    axes[0].set_xlabel('Classes')
    axes[0].set_ylabel('Count')
    axes[0].tick_params(axis='x', rotation=45)
    
    # Add count labels on bars
    for i, v in enumerate(class_counts):
        axes[0].text(i, v, str(v), ha='center', va='bottom')
    
    # Pie chart
    axes[1].pie(class_percentages, labels=class_percentages.index, autopct='%1.1f%%',
                startangle=90, colors=sns.color_palette('pastel'))
    axes[1].set_title(f'Class Distribution (Percentage) - {dataset_name}')
    
    plt.tight_layout()
    plt.savefig(f'notebooks/{dataset_name.replace(" ", "_")}_class_distribution.png', dpi=300, bbox_inches='tight')
    plt.show()


def detect_outliers(df, dataset_name):
    """Detect outliers using IQR and Z-score methods"""
    print(f"\n{'-'*60}")
    print(f"OUTLIER DETECTION: {dataset_name}")
    print(f"{'-'*60}")
    
    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    
    if not numeric_cols:
        print("No numeric columns found for outlier detection.")
        return
    
    outlier_summary = []
    
    for col in numeric_cols:
        # IQR method
        Q1 = df[col].quantile(0.25)
        Q3 = df[col].quantile(0.75)
        IQR = Q3 - Q1
        lower_bound = Q1 - 1.5 * IQR
        upper_bound = Q3 + 1.5 * IQR
        
        outliers_iqr = df[(df[col] < lower_bound) | (df[col] > upper_bound)][col]
        
        # Z-score method
        z_scores = np.abs(stats.zscore(df[col].dropna()))
        outliers_zscore = df[col][z_scores > 3]
        
        outlier_summary.append({
            'Column': col,
            'IQR_Outliers': len(outliers_iqr),
            'IQR_Percentage': (len(outliers_iqr) / len(df)) * 100,
            'ZScore_Outliers': len(outliers_zscore),
            'ZScore_Percentage': (len(outliers_zscore) / len(df)) * 100
        })
    
    outlier_df = pd.DataFrame(outlier_summary)
    print(outlier_df)
    
    # Visualize outliers for columns with significant outliers
    cols_with_outliers = outlier_df[outlier_df['IQR_Percentage'] > 5]['Column'].tolist()
    
    if cols_with_outliers:
        print(f"\nVisualizing outliers for columns with >5% outliers:")
        n_cols = min(3, len(cols_with_outliers))
        n_rows = (len(cols_with_outliers) + n_cols - 1) // n_cols
        
        fig, axes = plt.subplots(n_rows, n_cols, figsize=(15, 5*n_rows))
        
        # Ensure axes is always a 2D array for consistent indexing
        if n_rows == 1 and n_cols == 1:
            axes = [[axes]]
        elif n_rows == 1:
            axes = [axes]
        elif n_cols == 1:
            axes = [[ax] for ax in axes]
        
        for i, col in enumerate(cols_with_outliers):
            row = i // n_cols
            col_idx = i % n_cols
            axes[row][col_idx].scatter(range(len(df)), df[col], alpha=0.5, s=10)
            axes[row][col_idx].set_title(f'Outlier Visualization: {col}')
            axes[row][col_idx].set_xlabel('Index')
            axes[row][col_idx].set_ylabel(col)
            axes[row][col_idx].grid(True, alpha=0.3)
        
        # Hide unused subplots
        for row_idx in range(n_rows):
            for col_idx in range(n_cols):
                if row_idx * n_cols + col_idx >= len(cols_with_outliers):
                    axes[row_idx][col_idx].set_visible(False)
        
        plt.tight_layout()
        plt.savefig(f'notebooks/{dataset_name.replace(" ", "_")}_outliers.png', dpi=300, bbox_inches='tight')
        plt.show()


def print_statistical_summary(df, dataset_name):
    """Print comprehensive statistical summary"""
    print(f"\n{'-'*60}")
    print(f"STATISTICAL SUMMARY: {dataset_name}")
    print(f"{'-'*60}")
    
    # Numeric columns
    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    if numeric_cols:
        print("\nNumeric Columns Statistics:")
        print(df[numeric_cols].describe())
    
    # Categorical columns
    categorical_cols = df.select_dtypes(include=['object']).columns.tolist()
    if categorical_cols:
        print("\nCategorical Columns Statistics:")
        for col in categorical_cols:
            print(f"\n{col}:")
            print(df[col].value_counts())
            print(f"Unique values: {df[col].nunique()}")
