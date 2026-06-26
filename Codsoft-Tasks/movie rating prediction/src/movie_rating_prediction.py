"""
Movie Rating Prediction Model
=============================
This project builds a machine learning model to predict IMDb movie ratings
using features like genre, director, actors, year, duration, and votes.

Author: Kalyani Konde
Date: 2026
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.model_selection import train_test_split, cross_val_score, GridSearchCV
from sklearn.preprocessing import StandardScaler, MultiLabelBinarizer
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.linear_model import LinearRegression, Ridge
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score
import warnings
warnings.filterwarnings('ignore')

# Set random seed for reproducibility
np.random.seed(42)

print("=" * 80)
print("MOVIE RATING PREDICTION - IMDb INDIA DATASET")
print("=" * 80)

# ============================================================================
# STEP 1: DATA LOADING AND EXPLORATION
# ============================================================================
print("\n[STEP 1] Loading and Exploring Data...")
print("-" * 80)

# Load dataset
df = pd.read_csv('data/IMDb Movies India.csv', encoding='latin-1')
print(f"Dataset shape: {df.shape}")
print(f"Total records: {len(df)}, Total columns: {len(df.columns)}\n")

# Display first few rows
print("First 5 rows:")
print(df.head())
print("\nColumn names and data types:")
print(df.dtypes)
print("\nDataset info:")
print(df.info())

# Check missing values
print("\nMissing values count:")
missing_stats = pd.DataFrame({
    'Column': df.columns,
    'Missing_Count': df.isnull().sum(),
    'Missing_Percentage': (df.isnull().sum() / len(df) * 100).round(2)
})
print(missing_stats)

# ============================================================================
# STEP 2: DATA CLEANING AND PREPROCESSING
# ============================================================================
print("\n[STEP 2] Data Cleaning and Preprocessing...")
print("-" * 80)

# Create a copy for processing
df_clean = df.copy()

# 2.1: Handle Duration - Remove 'min' and convert to numeric
df_clean['Duration'] = df_clean['Duration'].fillna('').str.replace(' min', '')
df_clean['Duration'] = pd.to_numeric(df_clean['Duration'], errors='coerce')

# 2.2: Handle Votes - Remove commas and convert to numeric
df_clean['Votes'] = df_clean['Votes'].fillna('').str.replace(',', '')
df_clean['Votes'] = pd.to_numeric(df_clean['Votes'], errors='coerce')

# 2.3: Clean Year - Remove parentheses and convert to numeric
df_clean['Year'] = df_clean['Year'].fillna('').str.replace('(', '').str.replace(')', '')
df_clean['Year'] = pd.to_numeric(df_clean['Year'], errors='coerce')

# 2.4: Target variable - Rating
# Keep only rows with valid ratings (our target variable)
df_clean = df_clean[df_clean['Rating'].notna()].copy()
print(f"Records with valid ratings: {len(df_clean)} (removed {len(df) - len(df_clean)} records)")

# 2.5: Remove records with missing critical features
df_clean = df_clean.dropna(subset=['Genre', 'Director', 'Year'])
print(f"After removing critical missing values: {len(df_clean)} records\n")

# Fill remaining missing numeric values with median
df_clean['Duration'].fillna(df_clean['Duration'].median(), inplace=True)
df_clean['Votes'].fillna(df_clean['Votes'].median(), inplace=True)

# Fill actor columns with 'Unknown'
df_clean['Actor 1'].fillna('Unknown', inplace=True)
df_clean['Actor 2'].fillna('Unknown', inplace=True)
df_clean['Actor 3'].fillna('Unknown', inplace=True)

print("Data cleaning summary:")
print(f"  - Duration: converted to numeric, missing filled with median")
print(f"  - Votes: cleaned and converted to numeric")
print(f"  - Year: extracted and converted to numeric")
print(f"  - Actors: missing values filled with 'Unknown'")
print(f"  - Final clean dataset: {df_clean.shape[0]} records, {df_clean.shape[1]} columns")

# Display statistics
print("\nStatistical Summary:")
print(df_clean[['Year', 'Duration', 'Votes', 'Rating']].describe())

# ============================================================================
# STEP 3: FEATURE ENGINEERING
# ============================================================================
print("\n[STEP 3] Feature Engineering...")
print("-" * 80)

# 3.1: Extract features from Rating (Target)
X = df_clean.copy()
y = X.pop('Rating')

# 3.2: Genre Processing - One-hot encode primary genres
# Handle multi-genre entries (e.g., "Drama, Comedy")
def extract_genres(genre_str):
    if pd.isna(genre_str):
        return []
    return [g.strip() for g in str(genre_str).split(',')]

# Get all unique genres
all_genres = set()
for genres in X['Genre'].apply(extract_genres):
    all_genres.update(genres)

print(f"Unique genres found: {len(all_genres)}")
print(f"Genres: {sorted(list(all_genres))}")

# Create dummy variables for top genres (to avoid too many features)
top_genres = df_clean['Genre'].apply(extract_genres).explode().value_counts().head(15).index.tolist()
print(f"Using top {len(top_genres)} genres: {top_genres}\n")

for genre in top_genres:
    X[f'Genre_{genre}'] = X['Genre'].apply(lambda x: 1 if genre in extract_genres(x) else 0)

# 3.3: Director - Count movies by director (popular directors tend to have higher ratings)
director_counts = X['Director'].value_counts()
X['Director_Popularity'] = X['Director'].map(director_counts).fillna(0)
print(f"Director popularity feature: {X['Director_Popularity'].describe()}")

# 3.4: Actor features - Count appearances
actor1_counts = X['Actor 1'].value_counts()
actor2_counts = X['Actor 2'].value_counts()
actor3_counts = X['Actor 3'].value_counts()

X['Actor1_Popularity'] = X['Actor 1'].map(actor1_counts).fillna(0)
X['Actor2_Popularity'] = X['Actor 2'].map(actor2_counts).fillna(0)
X['Actor3_Popularity'] = X['Actor 3'].map(actor3_counts).fillna(0)

X['Total_Actor_Popularity'] = X['Actor1_Popularity'] + X['Actor2_Popularity'] + X['Actor3_Popularity']
print(f"Actor popularity features created")

# 3.5: Temporal features
X['Movie_Age'] = 2024 - X['Year']
X['Year_Scaled'] = X['Year'] / 100  # Scale for model compatibility

# 3.6: Engagement features
X['Votes_Log'] = np.log1p(X['Votes'])  # Log transform for skewed distribution
X['Votes_Scaled'] = (X['Votes'] - X['Votes'].mean()) / X['Votes'].std()

# 3.7: Drop original categorical columns that we've encoded
X_engineered = X.drop(['Name', 'Genre', 'Director', 'Actor 1', 'Actor 2', 'Actor 3'], axis=1)

print(f"\nEngineered features created: {X_engineered.shape[1]} features")
print(f"Feature list:")
for i, col in enumerate(X_engineered.columns, 1):
    print(f"  {i:2d}. {col}")

# ============================================================================
# STEP 4: DATA SPLITTING AND SCALING
# ============================================================================
print("\n[STEP 4] Data Splitting and Feature Scaling...")
print("-" * 80)

# Impute any remaining NaN values
from sklearn.impute import SimpleImputer
imputer = SimpleImputer(strategy='median')
X_engineered_imputed = pd.DataFrame(
    imputer.fit_transform(X_engineered),
    columns=X_engineered.columns
)

print(f"Imputed {(X_engineered_imputed.isna().sum()).sum()} missing values")

# Split data
X_train, X_test, y_train, y_test = train_test_split(
    X_engineered_imputed, y, test_size=0.2, random_state=42
)

print(f"Training set: {X_train.shape[0]} samples ({X_train.shape[1]} features)")
print(f"Testing set:  {X_test.shape[0]} samples")
print(f"Train-Test split: 80-20\n")

# Scale features
scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled = scaler.transform(X_test)

print("Features scaled using StandardScaler")
print(f"Training set mean: {X_train_scaled.mean():.4f}, std: {X_train_scaled.std():.4f}")
print(f"Testing set mean:  {X_test_scaled.mean():.4f}, std: {X_test_scaled.std():.4f}")

# ============================================================================
# STEP 5: MODEL BUILDING AND TRAINING
# ============================================================================
print("\n[STEP 5] Building and Training Models...")
print("-" * 80)

models = {
    'Linear Regression': LinearRegression(),
    'Ridge Regression': Ridge(alpha=1.0),
    'Random Forest': RandomForestRegressor(
        n_estimators=100, 
        max_depth=15, 
        min_samples_split=5,
        random_state=42,
        n_jobs=-1
    ),
    'Gradient Boosting': GradientBoostingRegressor(
        n_estimators=100,
        learning_rate=0.1,
        max_depth=5,
        random_state=42
    )
}

results = {}

for name, model in models.items():
    print(f"\nTraining {name}...")
    
    # Use scaled data for all models
    model.fit(X_train_scaled, y_train)
    
    # Predictions
    y_train_pred = model.predict(X_train_scaled)
    y_test_pred = model.predict(X_test_scaled)
    
    # Metrics
    train_r2 = r2_score(y_train, y_train_pred)
    test_r2 = r2_score(y_test, y_test_pred)
    train_rmse = np.sqrt(mean_squared_error(y_train, y_train_pred))
    test_rmse = np.sqrt(mean_squared_error(y_test, y_test_pred))
    test_mae = mean_absolute_error(y_test, y_test_pred)
    
    # Cross-validation
    cv_scores = cross_val_score(model, X_train_scaled, y_train, cv=5, scoring='r2')
    
    results[name] = {
        'model': model,
        'train_r2': train_r2,
        'test_r2': test_r2,
        'train_rmse': train_rmse,
        'test_rmse': test_rmse,
        'test_mae': test_mae,
        'cv_mean': cv_scores.mean(),
        'cv_std': cv_scores.std(),
        'y_test_pred': y_test_pred
    }
    
    print(f"  Train R²: {train_r2:.4f}, Test R²: {test_r2:.4f}")
    print(f"  Test RMSE: {test_rmse:.4f}, Test MAE: {test_mae:.4f}")
    print(f"  CV Score: {cv_scores.mean():.4f} (+/- {cv_scores.std():.4f})")

# ============================================================================
# STEP 6: MODEL EVALUATION AND COMPARISON
# ============================================================================
print("\n[STEP 6] Model Evaluation and Comparison...")
print("-" * 80)

# Create comparison dataframe
comparison_df = pd.DataFrame({
    'Model': list(results.keys()),
    'Train R²': [results[m]['train_r2'] for m in results.keys()],
    'Test R²': [results[m]['test_r2'] for m in results.keys()],
    'Test RMSE': [results[m]['test_rmse'] for m in results.keys()],
    'Test MAE': [results[m]['test_mae'] for m in results.keys()],
    'CV Mean': [results[m]['cv_mean'] for m in results.keys()],
    'CV Std': [results[m]['cv_std'] for m in results.keys()]
})

print("\nModel Performance Comparison:")
print(comparison_df.to_string(index=False))

# Find best model
best_model_name = comparison_df.loc[comparison_df['Test R²'].idxmax(), 'Model']
best_model = results[best_model_name]['model']
print(f"\n🏆 Best Model: {best_model_name}")
print(f"   Test R² Score: {results[best_model_name]['test_r2']:.4f}")
print(f"   Test RMSE: {results[best_model_name]['test_rmse']:.4f}")

# ============================================================================
# STEP 7: FEATURE IMPORTANCE (for tree-based models)
# ============================================================================
print("\n[STEP 7] Feature Importance Analysis...")
print("-" * 80)

if best_model_name in ['Random Forest', 'Gradient Boosting']:
    feature_importance = pd.DataFrame({
        'Feature': X_engineered.columns,
        'Importance': best_model.feature_importances_
    }).sort_values('Importance', ascending=False)
    
    print(f"\nTop 15 Most Important Features ({best_model_name}):")
    print(feature_importance.head(15).to_string(index=False))

# ============================================================================
# STEP 8: PREDICTION EXAMPLES
# ============================================================================
print("\n[STEP 8] Sample Predictions...")
print("-" * 80)

# Show some predictions
sample_indices = np.random.choice(len(y_test), 10, replace=False)
sample_actual = y_test.iloc[sample_indices].values
sample_pred = results[best_model_name]['y_test_pred'][sample_indices]

prediction_df = pd.DataFrame({
    'Actual Rating': sample_actual,
    'Predicted Rating': sample_pred,
    'Difference': np.abs(sample_actual - sample_pred)
})

print("\nSample Predictions (10 random test samples):")
print(prediction_df.to_string(index=False))
print(f"\nMean Absolute Error on samples: {prediction_df['Difference'].mean():.4f}")

# ============================================================================
# STEP 9: VISUALIZATION
# ============================================================================
print("\n[STEP 9] Creating Visualizations...")
print("-" * 80)

fig, axes = plt.subplots(2, 2, figsize=(14, 10))
fig.suptitle('Movie Rating Prediction - Model Performance Analysis', fontsize=16, fontweight='bold')

# Plot 1: Actual vs Predicted (Best Model)
ax1 = axes[0, 0]
ax1.scatter(y_test, results[best_model_name]['y_test_pred'], alpha=0.5, edgecolors='k', linewidth=0.5)
ax1.plot([y_test.min(), y_test.max()], [y_test.min(), y_test.max()], 'r--', lw=2, label='Perfect Prediction')
ax1.set_xlabel('Actual Rating', fontsize=11)
ax1.set_ylabel('Predicted Rating', fontsize=11)
ax1.set_title(f'Actual vs Predicted Ratings ({best_model_name})', fontsize=12, fontweight='bold')
ax1.legend()
ax1.grid(True, alpha=0.3)

# Plot 2: Model Comparison - Test R² Scores
ax2 = axes[0, 1]
colors = ['#2ecc71' if m == best_model_name else '#3498db' for m in comparison_df['Model']]
bars = ax2.barh(comparison_df['Model'], comparison_df['Test R²'], color=colors)
ax2.set_xlabel('Test R² Score', fontsize=11)
ax2.set_title('Model Comparison - R² Scores', fontsize=12, fontweight='bold')
ax2.set_xlim([0, 1])
for i, v in enumerate(comparison_df['Test R²']):
    ax2.text(v + 0.02, i, f'{v:.4f}', va='center', fontweight='bold')
ax2.grid(True, alpha=0.3, axis='x')

# Plot 3: Model Comparison - RMSE
ax3 = axes[1, 0]
colors = ['#2ecc71' if m == best_model_name else '#3498db' for m in comparison_df['Model']]
ax3.barh(comparison_df['Model'], comparison_df['Test RMSE'], color=colors)
ax3.set_xlabel('Test RMSE', fontsize=11)
ax3.set_title('Model Comparison - Root Mean Squared Error', fontsize=12, fontweight='bold')
for i, v in enumerate(comparison_df['Test RMSE']):
    ax3.text(v + 0.05, i, f'{v:.4f}', va='center', fontweight='bold')
ax3.grid(True, alpha=0.3, axis='x')

# Plot 4: Residuals Distribution
ax4 = axes[1, 1]
residuals = y_test - results[best_model_name]['y_test_pred']
ax4.hist(residuals, bins=30, edgecolor='black', alpha=0.7, color='#e74c3c')
ax4.axvline(residuals.mean(), color='green', linestyle='--', linewidth=2, label=f'Mean: {residuals.mean():.4f}')
ax4.axvline(0, color='red', linestyle='--', linewidth=2, label='Zero Error')
ax4.set_xlabel('Prediction Error', fontsize=11)
ax4.set_ylabel('Frequency', fontsize=11)
ax4.set_title('Residuals Distribution', fontsize=12, fontweight='bold')
ax4.legend()
ax4.grid(True, alpha=0.3, axis='y')

plt.tight_layout()
plt.savefig('model_performance.png', dpi=300, bbox_inches='tight')
print("✓ Saved: model_performance.png")
plt.show()

# Feature Importance Plot (if applicable)
if best_model_name in ['Random Forest', 'Gradient Boosting']:
    fig, ax = plt.subplots(figsize=(12, 8))
    top_features = feature_importance.head(15)
    ax.barh(range(len(top_features)), top_features['Importance'], color='#3498db', edgecolor='black')
    ax.set_yticks(range(len(top_features)))
    ax.set_yticklabels(top_features['Feature'])
    ax.set_xlabel('Importance Score', fontsize=12, fontweight='bold')
    ax.set_title(f'Top 15 Feature Importances - {best_model_name}', fontsize=14, fontweight='bold')
    ax.invert_yaxis()
    ax.grid(True, alpha=0.3, axis='x')
    
    for i, v in enumerate(top_features['Importance']):
        ax.text(v + 0.002, i, f'{v:.4f}', va='center', fontweight='bold')
    
    plt.tight_layout()
    plt.savefig('feature_importance.png', dpi=300, bbox_inches='tight')
    print("✓ Saved: feature_importance.png")
    plt.show()

# ============================================================================
# STEP 10: SUMMARY REPORT
# ============================================================================
print("\n" + "=" * 80)
print("SUMMARY REPORT")
print("=" * 80)

print(f"""
Dataset Information:
  - Total Records (after cleaning): {len(df_clean)}
  - Features Used: {X_engineered.shape[1]}
  - Target Variable: Movie Rating (IMDb)
  - Rating Range: {y.min():.1f} - {y.max():.1f}

Model Performance:
  - Best Model: {best_model_name}
  - Test R² Score: {results[best_model_name]['test_r2']:.4f}
  - Test RMSE: {results[best_model_name]['test_rmse']:.4f}
  - Test MAE: {results[best_model_name]['test_mae']:.4f}
  - Cross-Validation Score: {results[best_model_name]['cv_mean']:.4f} ± {results[best_model_name]['cv_std']:.4f}

Key Insights:
  - The model explains {results[best_model_name]['test_r2']*100:.2f}% of variance in movie ratings
  - Average prediction error: {results[best_model_name]['test_mae']:.4f} rating points
  - Total unique genres: {len(all_genres)}
  - Genres used for features: {len(top_genres)}
  - Most influential factors: Director popularity, Actor popularity, Vote count

Files Generated:
  - model_performance.png: Model comparison and residuals analysis
  - feature_importance.png: Top 15 most important features
""")

print("=" * 80)
print("✓ Movie Rating Prediction Model - COMPLETE!")
print("=" * 80)