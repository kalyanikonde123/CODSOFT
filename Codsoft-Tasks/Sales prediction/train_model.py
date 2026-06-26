import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_squared_error, r2_score, mean_absolute_error
import joblib
import os
import warnings
warnings.filterwarnings('ignore')

print("="*60)
print("📊 SALES PREDICTION MODEL TRAINING")
print("="*60)

# Check if data file exists
data_path = 'data/advertising.csv'
if not os.path.exists(data_path):
    print(f"❌ Error: {data_path} not found!")
    print("Please make sure the file exists in the 'data' folder.")
    exit(1)

# Load data
try:
    data = pd.read_csv(data_path)
    print(f"✅ Data loaded successfully!")
    print(f"📊 Total records: {len(data)}")
    print(f"\n📋 First 10 records:")
    print(data.head(10))
    print(f"\n📈 Data Statistics:")
    print(data.describe())
except Exception as e:
    print(f"❌ Error loading data: {e}")
    exit(1)

# Prepare features and target
X = data[['TV', 'Radio', 'Newspaper']]
y = data['Sales']

# Split data
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
print(f"\n📊 Training set: {len(X_train)} samples")
print(f"📊 Testing set: {len(X_test)} samples")

# Train model
print("\n🔄 Training Linear Regression model...")
model = LinearRegression()
model.fit(X_train, y_train)

# Cross-validation
cv_scores = cross_val_score(model, X_train, y_train, cv=5)
print(f"\n📊 Cross-validation scores: {cv_scores}")
print(f"📊 Average CV score: {cv_scores.mean():.4f} (+/- {cv_scores.std() * 2:.4f})")

# Make predictions
y_pred = model.predict(X_test)

# Evaluate model
mse = mean_squared_error(y_test, y_pred)
rmse = np.sqrt(mse)
mae = mean_absolute_error(y_test, y_pred)
r2 = r2_score(y_test, y_pred)

print(f"\n📈 Model Performance on Test Set:")
print(f"   • R-squared Score: {r2:.4f}")
print(f"   • Mean Absolute Error: {mae:.4f}")
print(f"   • Root Mean Squared Error: {rmse:.4f}")
print(f"   • Mean Squared Error: {mse:.4f}")

print(f"\n📊 Model Coefficients:")
print(f"   • Intercept: {model.intercept_:.4f}")
print(f"   • TV: {model.coef_[0]:.4f} (For each $1K TV spend, sales increase by ${model.coef_[0]:.2f}K)")
print(f"   • Radio: {model.coef_[1]:.4f} (For each $1K Radio spend, sales increase by ${model.coef_[1]:.2f}K)")
print(f"   • Newspaper: {model.coef_[2]:.4f} (For each $1K Newspaper spend, sales increase by ${model.coef_[2]:.2f}K)")

# Test predictions on sample data
print(f"\n🔍 Testing predictions on sample data:")
sample_data = data.head(5)
for idx, row in sample_data.iterrows():
    pred = model.predict([[row['TV'], row['Radio'], row['Newspaper']]])[0]
    actual = row['Sales']
    print(f"   Row {idx+1}: TV={row['TV']:.1f}, Radio={row['Radio']:.1f}, News={row['Newspaper']:.1f} → Predicted: ${pred:.2f}K, Actual: ${actual:.2f}K, Error: ${abs(pred-actual):.2f}K")

# Save model
try:
    joblib.dump(model, 'sales_model.joblib')
    print(f"\n✅ Model saved as 'sales_model.joblib'")
except Exception as e:
    print(f"❌ Error saving model: {e}")

# Also save the model with a different name for backup
try:
    joblib.dump(model, 'static/sales_model.joblib')
    print(f"✅ Model also saved in static folder")
except:
    pass

print("\n" + "="*60)
print("🎯 Training Complete! You can now run: python app.py")
print("="*60)

# Verify the model works with your specific example
print("\n🔍 Verifying with your example:")
tv, radio, newspaper = 17.2, 45.9, 69.3
pred = model.predict([[tv, radio, newspaper]])[0]
print(f"   Input: TV={tv}, Radio={radio}, Newspaper={newspaper}")
print(f"   Predicted Sales: ${pred:.2f}K")
print(f"   Actual Sales from data: 12.0K")
print(f"   Difference: ${abs(pred-12.0):.2f}K")