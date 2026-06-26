# 🚢 Titanic Survival Prediction
**CodSoft Data Science Internship — Task 1**

## 📌 Objective
Build a machine learning model to predict whether a Titanic passenger survived, based on features like age, gender, ticket class, and fare.

## 📁 Project Structure
```
task-1-titanic/
├── data/
│   └── Titanic-Dataset.csv      ← Place your dataset here
├── titanic_survival.py          ← Main Python script
├── requirements.txt             ← Python dependencies
└── README.md                    ← This file
```

## 🗂️ Dataset
- **Source:** [Kaggle Titanic Dataset](https://www.kaggle.com/c/titanic/data)
- **Rows:** 891 passengers
- **Target column:** `Survived` (0 = No, 1 = Yes)

| Column | Description |
|--------|-------------|
| Pclass | Ticket class (1=1st, 2=2nd, 3=3rd) |
| Sex | Gender of the passenger |
| Age | Age in years |
| SibSp | # of siblings/spouses aboard |
| Parch | # of parents/children aboard |
| Fare | Passenger fare paid |
| Embarked | Port of embarkation (S/C/Q) |

## ⚙️ Setup & Run

### 1. Clone the repository
```bash
git clone https://github.com/YOUR_USERNAME/CODSOFT.git
cd CODSOFT/task-1-titanic
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Add the dataset
Copy `Titanic-Dataset.csv` into the `data/` folder.

### 4. Run the script
```bash
python titanic_survival.py
```

## 🤖 Model
- **Algorithm:** Random Forest Classifier
- **Parameters:** `n_estimators=100`, `max_depth=5`, `random_state=42`
- **Train/Test Split:** 80% / 20%

## 📊 Results

| Metric | Score |
|--------|-------|
| Training Accuracy | ~85% |
| Testing Accuracy | ~82% |

## 💡 Key Findings
1. **Gender** was the strongest predictor — women had ~74% survival rate vs ~19% for men
2. **Passenger Class** — 1st class passengers had significantly higher survival rates
3. **Age** — children were prioritised for lifeboats
4. **Family Size** — small families (2–4) had better survival odds than solo travellers or very large groups

## 🛠️ Tech Stack
- Python 3.x
- Pandas, NumPy
- Scikit-learn

## 👩‍💻 Author
**Kalyani** — B.Tech AI & Data Science, Vishwakarma University, Pune
CodSoft Data Science Internship