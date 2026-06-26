# =============================================================================
# TITANIC SURVIVAL PREDICTION - CodSoft Data Science Internship Task 1
# Author: Kalyani
# Description: Predict whether a Titanic passenger survived using Random Forest
# =============================================================================

# ── STEP 0: Import Libraries ──────────────────────────────────────────────────
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score, classification_report, confusion_matrix
)
import warnings
warnings.filterwarnings('ignore')

print("=" * 60)
print("  🚢  TITANIC SURVIVAL PREDICTION  🚢")
print("       CodSoft Data Science Internship - Task 1")
print("=" * 60)


# ── STEP 1: Load Data ─────────────────────────────────────────────────────────
print("\n📂 STEP 1: Loading Dataset...")
print("-" * 40)

# ⚠️  Change this path if your CSV is somewhere else
DATA_PATH = "data/Titanic-Dataset.csv"

try:
    df = pd.read_csv(DATA_PATH)
    print(f"✅ Dataset loaded successfully!")
    print(f"   Rows: {df.shape[0]}  |  Columns: {df.shape[1]}")
except FileNotFoundError:
    print(f"❌ ERROR: File not found at '{DATA_PATH}'")
    print("   → Make sure you copied the CSV into the 'data/' folder.")
    raise


# ── STEP 2: Explore Data ──────────────────────────────────────────────────────
print("\n🔍 STEP 2: Exploring the Dataset...")
print("-" * 40)

print("\n📋 First 5 rows:")
print(df.head().to_string())

print("\n📊 Basic Statistics:")
print(df.describe().to_string())

print("\n❓ Missing Values:")
missing = df.isnull().sum()
missing = missing[missing > 0]
for col, count in missing.items():
    pct = round(count / len(df) * 100, 1)
    print(f"   {col}: {count} missing ({pct}%)")

print("\n👫 Survival Rate by Gender:")
gender_survival = df.groupby('Sex')['Survived'].mean().round(3) * 100
for gender, rate in gender_survival.items():
    bar = "█" * int(rate // 5)
    print(f"   {gender.capitalize():6s}: {rate:.1f}% survived  {bar}")

print("\n🎫 Survival Rate by Passenger Class:")
class_survival = df.groupby('Pclass')['Survived'].mean().round(3) * 100
class_labels = {1: "1st (Rich)", 2: "2nd (Middle)", 3: "3rd (Poor)"}
for pclass, rate in class_survival.items():
    bar = "█" * int(rate // 5)
    print(f"   {class_labels[pclass]:14s}: {rate:.1f}% survived  {bar}")

overall_rate = df['Survived'].mean() * 100
print(f"\n   Overall survival rate: {overall_rate:.1f}%")


# ── STEP 3: Clean Data ────────────────────────────────────────────────────────
print("\n🧹 STEP 3: Cleaning Data...")
print("-" * 40)

# Drop columns that won't help the model
# PassengerId  = just a number, no predictive value
# Name         = text, too unique to use directly
# Ticket       = alphanumeric codes, inconsistent
# Cabin        = 77% missing, unreliable
cols_to_drop = ['PassengerId', 'Name', 'Ticket', 'Cabin']
df.drop(columns=cols_to_drop, inplace=True)
print(f"🗑️  Dropped columns: {cols_to_drop}")

# Fill missing Age values with the median age
# Median is better than mean because it's less affected by outliers
age_median = df['Age'].median()
df['Age'].fillna(age_median, inplace=True)
print(f"✅ Filled {177} missing Age values with median: {age_median}")

# Fill missing Embarked (port) with the most common port
embarked_mode = df['Embarked'].mode()[0]
df['Embarked'].fillna(embarked_mode, inplace=True)
print(f"✅ Filled 2 missing Embarked values with mode: '{embarked_mode}'")

# Convert Sex: male → 0, female → 1
# Machine learning models need numbers, not text
df['Sex'] = df['Sex'].map({'male': 0, 'female': 1})
print("✅ Encoded Sex: male=0, female=1")

# Convert Embarked: S=0, C=1, Q=2
# S = Southampton (England), C = Cherbourg (France), Q = Queenstown (Ireland)
df['Embarked'] = df['Embarked'].map({'S': 0, 'C': 1, 'Q': 2})
print("✅ Encoded Embarked: S=0, C=1, Q=2")

print(f"\n   No missing values remaining: {df.isnull().sum().sum() == 0}")


# ── STEP 4: Feature Engineering ───────────────────────────────────────────────
print("\n⚙️  STEP 4: Creating New Features...")
print("-" * 40)

# FamilySize = total people travelling together (yourself + siblings/spouse + parents/children)
df['FamilySize'] = df['SibSp'] + df['Parch'] + 1
print("✅ Created FamilySize = SibSp + Parch + 1")

# IsAlone = 1 if travelling alone, 0 if with family
# Research shows solo travellers had different survival chances
df['IsAlone'] = (df['FamilySize'] == 1).astype(int)
print("✅ Created IsAlone = 1 if FamilySize is 1, else 0")

alone_count  = df['IsAlone'].sum()
family_count = len(df) - alone_count
print(f"   Solo travellers: {alone_count}  |  With family: {family_count}")


# ── STEP 5: Prepare Features ──────────────────────────────────────────────────
print("\n🎯 STEP 5: Preparing Features for Model...")
print("-" * 40)

# X = input features (what the model learns from)
# y = target label (what we want to predict: 0=died, 1=survived)
FEATURES = ['Pclass', 'Sex', 'Age', 'SibSp', 'Parch',
            'Fare', 'Embarked', 'FamilySize', 'IsAlone']

X = df[FEATURES]
y = df['Survived']

print(f"   Features used ({len(FEATURES)}): {FEATURES}")
print(f"   Total samples: {len(X)}")

# Split: 80% for training, 20% for testing
# random_state=42 ensures the same split every time you run the code
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.20, random_state=42
)
print(f"   Training samples : {len(X_train)} (80%)")
print(f"   Testing samples  : {len(X_test)} (20%)")


# ── STEP 6: Build Model ───────────────────────────────────────────────────────
print("\n🌲 STEP 6: Building Random Forest Model...")
print("-" * 40)
print("   (Random Forest = many decision trees voting together)")

# n_estimators=100 → build 100 different decision trees
# max_depth=5      → each tree can ask at most 5 questions deep
# random_state=42  → reproducible results
model = RandomForestClassifier(
    n_estimators=100,
    max_depth=5,
    random_state=42
)
model.fit(X_train, y_train)
print("✅ Model trained successfully!")


# ── STEP 7: Evaluate Model ────────────────────────────────────────────────────
print("\n📈 STEP 7: Evaluating Model Performance...")
print("-" * 40)

train_acc = accuracy_score(y_train, model.predict(X_train)) * 100
test_acc  = accuracy_score(y_test,  model.predict(X_test))  * 100

print(f"\n   🏋️  Training Accuracy : {train_acc:.2f}%")
print(f"   🧪 Testing Accuracy  : {test_acc:.2f}%")

# Gap < 5% is good — means the model generalises well
gap = train_acc - test_acc
if gap < 5:
    print(f"   ✅ Gap ({gap:.1f}%) is small — model generalises well (no overfitting)")
else:
    print(f"   ⚠️  Gap ({gap:.1f}%) is large — model might be overfitting")

# Classification Report
# Precision = of all predicted survivors, how many actually survived?
# Recall    = of all actual survivors, how many did the model catch?
# F1-Score  = harmonic mean of precision and recall (balance between the two)
print("\n📋 Classification Report:")
print("   (0 = Did Not Survive, 1 = Survived)")
y_pred = model.predict(X_test)
report = classification_report(y_test, y_pred,
                                target_names=['Did Not Survive', 'Survived'])
# Indent the report for clean printing
for line in report.split('\n'):
    print(f"   {line}")

# Confusion Matrix
cm = confusion_matrix(y_test, y_pred)
tn, fp, fn, tp = cm.ravel()
print("\n🔢 Confusion Matrix Explained:")
print(f"   ✅ True Negatives  (correctly predicted DEATH)    : {tn}")
print(f"   ✅ True Positives  (correctly predicted SURVIVAL) : {tp}")
print(f"   ❌ False Positives (predicted survived, actually died) : {fp}")
print(f"   ❌ False Negatives (predicted died, actually survived) : {fn}")

# Feature Importance
print("\n🏆 Feature Importance Ranking:")
print("   (Higher % = more influence on survival prediction)")
importances = pd.Series(model.feature_importances_, index=FEATURES)
importances = importances.sort_values(ascending=False)
for feat, imp in importances.items():
    bar = "█" * int(imp * 100 // 2)
    print(f"   {feat:12s}: {imp*100:5.2f}%  {bar}")


# ── STEP 8: Example Predictions ───────────────────────────────────────────────
print("\n🎭 STEP 8: Testing on Example Passengers...")
print("-" * 40)

# Each row: [Pclass, Sex, Age, SibSp, Parch, Fare, Embarked, FamilySize, IsAlone]
# Sex: 0=male, 1=female  |  Embarked: 0=S, 1=C, 2=Q
sample_passengers = pd.DataFrame({
    'Pclass'    : [1,    3,    2   ],
    'Sex'       : [1,    0,    1   ],   # female, male, female
    'Age'       : [35,   20,   30  ],
    'SibSp'     : [1,    0,    1   ],
    'Parch'     : [0,    0,    2   ],
    'Fare'      : [100,  8,    26  ],
    'Embarked'  : [0,    0,    0   ],
    'FamilySize': [2,    1,    4   ],
    'IsAlone'   : [0,    1,    0   ],
})

descriptions = [
    "Rich 1st-class woman (age 35, with husband)",
    "Poor 3rd-class man  (age 20, travelling alone)",
    "2nd-class family    (mother, age 30, with husband + 2 kids)",
]

predictions  = model.predict(sample_passengers)
probabilities = model.predict_proba(sample_passengers)

print()
for i, (desc, pred, prob) in enumerate(
        zip(descriptions, predictions, probabilities)):
    result      = "✅ SURVIVED" if pred == 1 else "❌ DID NOT SURVIVE"
    confidence  = prob[pred] * 100
    print(f"   Passenger {i+1}: {desc}")
    print(f"              → {result}  (confidence: {confidence:.1f}%)\n")


# ── STEP 9: Key Insights ──────────────────────────────────────────────────────
print("\n💡 STEP 9: Key Insights from the Analysis")
print("-" * 40)
print("""
   1. 🚺 GENDER was the biggest factor.
      Women had ~74% survival rate vs ~19% for men.
      ("Women and children first" was genuinely followed.)

   2. 💰 PASSENGER CLASS mattered enormously.
      1st class: ~63%  |  2nd class: ~47%  |  3rd class: ~24%
      Wealthier passengers had cabins closer to the lifeboats.

   3. 👶 AGE played a role — younger passengers, especially
      children, were prioritised for lifeboats.

   4. 💸 FARE correlates with class and cabin location, so
      higher fare → better survival odds indirectly.

   5. 👨‍👩‍👧 FAMILY SIZE has a sweet spot. Very large families
      struggled to coordinate; solo travellers also fared poorly.
      Small families of 2–4 had the best survival rates.
""")

print("=" * 60)
print("  ✅  Analysis Complete! Check the outputs above.")
print("=" * 60)