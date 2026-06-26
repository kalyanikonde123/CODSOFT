# MOVIE RATING PREDICTION WITH MACHINE LEARNING
## CodSoft Data Science Internship Project

---

## PROJECT OVERVIEW

This project develops a machine learning model to predict IMDb movie ratings based on features extracted from the IMDb India dataset. The goal is to analyze historical movie data and build a predictive model that can estimate movie ratings given features like genre, director, actors, year, duration, and audience votes.

### Dataset Information
- **Dataset Name**: IMDb Movies India
- **Total Records**: 15,509 movies
- **Valid Records (with ratings)**: 7,812 movies after cleaning
- **Rating Range**: 1.1 to 10.0
- **Features**: Genre, Year, Duration, Director, Actors, Votes

---

## PROJECT OBJECTIVES

1. **Data Exploration**: Understand the structure and characteristics of the IMDb dataset
2. **Data Preprocessing**: Clean and handle missing values, normalize data
3. **Feature Engineering**: Extract meaningful features from categorical and numerical data
4. **Model Development**: Build and train multiple regression models
5. **Model Evaluation**: Compare models using appropriate metrics
6. **Insights Generation**: Identify key factors influencing movie ratings

---

## METHODOLOGY

### Step 1: Data Loading and Exploration
- Loaded 15,509 movie records from the IMDb India CSV
- Identified 10 columns: Name, Year, Duration, Genre, Rating, Votes, Director, Actor 1/2/3
- Analyzed missing values: Rating (48.94%), Duration (53.32%), Genre (12.10%)
- Computed statistical summaries of numerical features

### Step 2: Data Cleaning and Preprocessing

#### Data Quality Issues Handled:
1. **Duration**: Removed "min" suffix, converted to numeric
2. **Votes**: Removed commas in numbers, converted to numeric
3. **Year**: Extracted from parentheses format, converted to numeric
4. **Missing Values**: 
   - Removed 7,590 records without ratings (target variable)
   - Filled missing Duration with median (132 minutes)
   - Filled missing Votes with median (57 votes)
   - Filled missing Actor names with "Unknown"

#### Result: 7,812 clean records ready for modeling

### Step 3: Feature Engineering

Engineered 27 features from the original data:

#### Categorical Features (One-Hot Encoded):
- **Genre Features** (15 most common genres):
  - Drama, Action, Romance, Comedy, Crime, Thriller, Family, Musical, Adventure, Mystery, Horror, Fantasy, Biography, Documentary, History

#### Popularity Features:
- **Director_Popularity**: Count of movies by each director
- **Actor1_Popularity, Actor2_Popularity, Actor3_Popularity**: Count of movies per actor
- **Total_Actor_Popularity**: Sum of all three actors' popularity

#### Temporal Features:
- **Year**: Release year
- **Year_Scaled**: Year divided by 100 for model compatibility
- **Movie_Age**: Years since release (2024 - Year)

#### Engagement Features:
- **Votes**: Number of votes received
- **Votes_Log**: Log-transformed votes (handles skewed distribution)
- **Votes_Scaled**: Standardized votes using z-score

#### Duration:
- Movie duration in minutes

### Step 4: Data Splitting and Scaling

- **Train-Test Split**: 80-20 ratio
  - Training set: 6,249 samples (80%)
  - Testing set: 1,563 samples (20%)
- **Feature Scaling**: StandardScaler (mean=0, std=1)
  - Applied to both training and testing datasets
  - Ensures all features have equal weight in model training

### Step 5: Model Building and Training

Four regression models were trained and compared:

#### 1. Linear Regression
- Simple baseline model
- Assumes linear relationship between features and rating
- **Test R²**: 0.2380, **Test RMSE**: 1.2102

#### 2. Ridge Regression
- Linear model with L2 regularization to prevent overfitting
- **Test R²**: 0.2380, **Test RMSE**: 1.2102

#### 3. Random Forest
- Ensemble of decision trees with 100 estimators
- Captures non-linear relationships
- **Test R²**: 0.4177, **Test RMSE**: 1.0580
- Shows signs of overfitting (Train R²: 0.7723)

#### 4. Gradient Boosting (Best Model)
- Sequential ensemble learning with 100 boosting rounds
- Iteratively improves weak learners
- **Test R²**: 0.4360, **Test RMSE**: 1.0412
- **Best generalization with lowest overfitting**

---

## MODEL RESULTS

### Best Model: Gradient Boosting

| Metric | Value |
|--------|-------|
| **Test R² Score** | 0.4360 |
| **Test RMSE** | 1.0412 |
| **Test MAE** | 0.7901 |
| **Cross-Validation Score** | 0.3857 ± 0.0206 |
| **Train R²** | 0.5824 |

### Model Interpretation:
- The model explains **43.60%** of the variance in movie ratings
- Average prediction error: **±0.79 rating points** (on a 1-10 scale)
- Standard deviation of ratings: 1.38
- The model performs moderately well, capturing important patterns while avoiding severe overfitting

### Model Comparison:

| Model | Test R² | Test RMSE | Test MAE | CV Mean |
|-------|---------|-----------|----------|---------|
| Linear Regression | 0.2380 | 1.2102 | 0.9540 | 0.2236 |
| Ridge Regression | 0.2380 | 1.2102 | 0.9540 | 0.2236 |
| Random Forest | 0.4177 | 1.0580 | 0.8049 | 0.3618 |
| **Gradient Boosting** | **0.4360** | **1.0412** | **0.7901** | **0.3857** |

---

## KEY FINDINGS

### Top 15 Most Important Features (in order of importance):

1. **Movie_Age** (13.26%) - How old the movie is
   - Newer or classic movies may have different rating patterns
   
2. **Total_Actor_Popularity** (11.39%) - Combined fame of all actors
   - Popular actors tend to be in better-rated movies
   
3. **Votes_Scaled** (10.48%) - Standardized vote count
   - More votes indicate higher audience engagement
   
4. **Votes_Log** (8.70%) - Log-transformed vote count
   - Captures non-linear relationship with popularity
   
5. **Votes** (8.05%) - Raw vote count
   
6. **Year** (7.00%) - Release year
   - Different eras have different rating distributions
   
7. **Year_Scaled** (6.41%)
   
8. **Duration** (4.73%) - Movie length in minutes
   
9. **Genre_Action** (3.91%) - Action genre indicator
   
10. **Director_Popularity** (3.53%) - Experience of director
   
11. **Genre_Documentary** (3.36%)
   
12. **Genre_Horror** (3.32%)
   
13-15. **Actor Popularity Features & Drama Genre**

### Key Insights:

1. **Engagement Matters**: Vote count in various forms (raw, log, scaled) accounts for ~27% of importance
   - Movies with more audience engagement tend to have higher ratings
   - Relationship is non-linear (hence log transformation is important)

2. **Cast and Crew Experience**: Popular directors and actors contribute ~15% to predictions
   - Established filmmakers produce better-rated movies
   - Famous actors elevate movie quality

3. **Temporal Patterns**: Movie age and year account for ~13%
   - Classic movies have different rating distributions
   - Modern movies may have rating inflation/deflation

4. **Genre Matters**: Genre features collectively account for ~10%
   - Action movies tend to be rated differently than documentaries
   - Multi-genre films have complex rating patterns

5. **Technical Aspects**: Duration accounts for ~5%
   - Movie length has some influence on ratings

### What ISN'T Strongly Important:
- Individual actor popularity (lower than expected)
- Specific drama/crime/comedy genres
- These features still provide value in combination

---

## PERFORMANCE ANALYSIS

### Actual vs Predicted Ratings:
- The scatter plot shows moderate correlation with the "perfect prediction" line
- Clustering around middle ratings (5-7) is common
- Model struggles most with extreme ratings (very high or very low)
- Some heteroscedasticity visible (wider spread at higher ratings)

### Residuals Distribution:
- Approximately normal distribution centered near zero
- Mean error: -0.0092 (very close to zero, indicating unbiased predictions)
- Symmetrical distribution suggests consistent performance across rating ranges

### Cross-Validation Results:
- CV Mean: 0.3857 ± 0.0206
- Small standard deviation indicates stable performance across different data splits
- Consistent with test performance

---

## SAMPLE PREDICTIONS

| Sample | Actual | Predicted | Error |
|--------|--------|-----------|-------|
| 1 | 7.2 | 7.11 | -0.09 |
| 2 | 5.3 | 5.59 | +0.29 |
| 3 | 6.3 | 6.18 | -0.12 |
| 4 | 4.0 | 5.29 | +1.29 |
| 5 | 6.4 | 7.39 | +0.99 |
| 6 | 8.1 | 6.85 | -1.25 |
| 7 | 2.0 | 5.41 | +3.41 |
| 8 | 7.1 | 6.73 | -0.37 |
| 9 | 8.5 | 7.57 | -0.93 |
| 10 | 6.7 | 6.85 | +0.15 |

**Average Absolute Error on samples: 0.89 rating points**

---

## LIMITATIONS AND FUTURE IMPROVEMENTS

### Current Limitations:
1. **R² of 0.436**: Model explains only 43% of variance
   - Other unmeasured factors influence ratings (plot, screenplay, cinematography, etc.)
   
2. **Missing Features**: Not captured in dataset
   - Plot synopsis and themes
   - Budget and production values
   - Awards and critical reception
   - Release timing and marketing
   
3. **Data Quality Issues**:
   - ~49% of records missing ratings
   - ~53% missing duration information
   - May introduce bias towards films with more metadata
   
4. **Extreme Predictions**:
   - Struggles with very low (<3) and very high (>9) ratings
   - Limited training samples at extremes

### Future Improvements:
1. **Feature Enrichment**:
   - Add plot keywords and themes using NLP
   - Include critic reviews and sentiment analysis
   - Add box office data and production budget
   
2. **Advanced Models**:
   - Deep learning with neural networks
   - LightGBM or XGBoost for better performance
   - Ensemble voting with multiple model types
   
3. **Hyperparameter Tuning**:
   - GridSearchCV for optimal parameters
   - Early stopping to prevent overfitting
   
4. **Temporal Dynamics**:
   - Time-series analysis for rating evolution
   - Seasonal patterns in movie releases
   
5. **Handling Class Imbalance**:
   - Most ratings between 4-7 (lack extreme ratings)
   - Stratified sampling or weighted loss functions

---

## TECHNICAL DETAILS

### Technologies Used:
- **Python 3.x**: Programming language
- **Pandas**: Data manipulation and analysis
- **NumPy**: Numerical computations
- **Scikit-learn**: Machine learning models and preprocessing
  - LinearRegression, Ridge, RandomForestRegressor, GradientBoostingRegressor
  - StandardScaler, SimpleImputer
  - train_test_split, cross_val_score
- **Matplotlib & Seaborn**: Data visualization

### Environment:
- Python 3.12
- scikit-learn 1.x
- pandas 2.x
- numpy 1.x

### Computational Resources:
- Training time: ~45 seconds for all models
- Memory usage: ~200MB for dataset and models
- Can be optimized for larger datasets using parallel processing

---

## HOW TO USE THE MODEL

### Running the Script:
```bash
python movie_rating_prediction.py
```

### Expected Output:
1. **Console Output**: Detailed step-by-step analysis and statistics
2. **model_performance.png**: Visualization of model metrics
3. **feature_importance.png**: Feature importance ranking

### Making New Predictions:
To predict rating for a new movie, prepare the following features:
- Year, Duration, Votes
- Genre (one-hot encoded for 15 main genres)
- Director popularity (number of previous movies)
- Actor popularity (number of previous movies for each actor)

Then use the trained Gradient Boosting model to generate predictions.

---

## CONCLUSION

This project successfully demonstrates a complete machine learning pipeline from data exploration to model deployment. The Gradient Boosting model achieves a test R² of 0.436 with an average prediction error of ~0.79 rating points, indicating reasonable predictive capability.

The analysis reveals that audience engagement (votes), cast/crew experience, and temporal factors are the strongest predictors of movie ratings. While there's room for improvement through additional features and advanced techniques, the current model provides a solid foundation for understanding and predicting movie ratings.

### Key Takeaways:
✓ Data quality and preprocessing are crucial for model performance
✓ Feature engineering transforms raw data into predictive signals
✓ Ensemble methods (Gradient Boosting) outperform linear models
✓ Feature importance analysis provides actionable insights
✓ Cross-validation ensures reliable performance estimates

---

**Project Date**: June 2026  
**Data Scientist**: Kalyani Konde  
**Dataset**: IMDb Movies India  
**Best Model**: Gradient Boosting Regressor  
**Test R² Score**: 0.4360