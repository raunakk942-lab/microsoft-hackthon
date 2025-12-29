import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.metrics import accuracy_score, roc_auc_score
import joblib
import json
from datetime import datetime
import os

np.random.seed(42)

def generate_training_data(n_samples=50000):
    data = []
    for i in range(n_samples):
        age = np.random.randint(21, 70)
        employment_type = np.random.choice(['Salaried', 'Self-Employed', 'Business'], p=[0.6, 0.25, 0.15])
        years_employed = np.random.randint(0, min(age - 20, 40))
        
        if employment_type == 'Salaried':
            annual_income = np.random.lognormal(12.5, 0.6) * 1000
        elif employment_type == 'Self-Employed':
            annual_income = np.random.lognormal(12.8, 0.8) * 1000
        else:
            annual_income = np.random.lognormal(13.2, 1.0) * 1000
        
        annual_income = max(120000, min(annual_income, 50000000))
        
        base_score = 300 + (age - 21) * 5 + (years_employed * 8)
        income_factor = np.log(annual_income / 100000) * 50
        cibil_score = int(base_score + income_factor + np.random.normal(0, 80))
        cibil_score = max(300, min(cibil_score, 900))
        
        loan_type = np.random.choice(['Personal Loan', 'Home Loan', 'Vehicle Loan', 'Education Loan', 'Business Loan'])
        
        if loan_type == 'Personal Loan':
            loan_amount = np.random.uniform(50000, min(annual_income * 3, 2000000))
        elif loan_type == 'Home Loan':
            loan_amount = np.random.uniform(500000, min(annual_income * 5, 10000000))
        elif loan_type == 'Vehicle Loan':
            loan_amount = np.random.uniform(200000, 2000000)
        elif loan_type == 'Education Loan':
            loan_amount = np.random.uniform(100000, 3000000)
        else:
            loan_amount = np.random.uniform(100000, min(annual_income * 4, 5000000))
        
        if np.random.random() < 0.4:
            existing_emi = np.random.uniform(0, annual_income / 12 * 0.4)
        else:
            existing_emi = 0
        
        monthly_income = annual_income / 12
        proposed_emi = loan_amount * 0.02
        total_emi = existing_emi + proposed_emi
        foir = total_emi / monthly_income if monthly_income > 0 else 1.0
        
        approval_score = 0
        if 23 <= age <= 60:
            approval_score += 15
        if annual_income >= 300000:
            approval_score += 20
        if cibil_score >= 750:
            approval_score += 30
        elif cibil_score >= 700:
            approval_score += 20
        elif cibil_score >= 650:
            approval_score += 10
        if foir <= 0.35:
            approval_score += 20
        elif foir <= 0.50:
            approval_score += 10
        if years_employed >= 3:
            approval_score += 10
        
        approved = 1 if (approval_score + np.random.normal(0, 10)) >= 50 else 0
        
        data.append({
            'age': age,
            'employment_type': employment_type,
            'years_employed': years_employed,
            'annual_income': annual_income,
            'cibil_score': cibil_score,
            'loan_type': loan_type,
            'loan_amount': loan_amount,
            'existing_emi': existing_emi,
            'foir': foir,
            'approved': approved
        })
    
    return pd.DataFrame(data)

print('Generating 50,000 training samples...')
df = generate_training_data(50000)
df.to_csv('data/loan_training_data.csv', index=False)
approved_count = df['approved'].sum()
rejected_count = len(df) - approved_count
print(f'Data saved! Approved: {approved_count}, Rejected: {rejected_count}')

le_employment = LabelEncoder()
le_loan_type = LabelEncoder()
df['employment_encoded'] = le_employment.fit_transform(df['employment_type'])
df['loan_type_encoded'] = le_loan_type.fit_transform(df['loan_type'])

features = ['age', 'years_employed', 'annual_income', 'cibil_score', 'loan_amount', 'existing_emi', 'foir', 'employment_encoded', 'loan_type_encoded']
X = df[features]
y = df['approved']

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled = scaler.transform(X_test)

print('\nTraining models...')
lr = LogisticRegression(max_iter=1000, random_state=42)
lr.fit(X_train_scaled, y_train)
acc_lr = accuracy_score(y_test, lr.predict(X_test_scaled))
print(f'Logistic Regression: {acc_lr:.4f}')

rf = RandomForestClassifier(n_estimators=100, max_depth=15, random_state=42, n_jobs=-1)
rf.fit(X_train_scaled, y_train)
acc_rf = accuracy_score(y_test, rf.predict(X_test_scaled))
print(f'Random Forest: {acc_rf:.4f}')

gb = GradientBoostingClassifier(n_estimators=100, max_depth=5, random_state=42)
gb.fit(X_train_scaled, y_train)
acc_gb = accuracy_score(y_test, gb.predict(X_test_scaled))
print(f'Gradient Boosting: {acc_gb:.4f}')

joblib.dump(lr, 'models/loan_approval_lr.pkl')
joblib.dump(rf, 'models/loan_approval_rf.pkl')
joblib.dump(gb, 'models/loan_approval_gb.pkl')
joblib.dump(scaler, 'models/feature_scaler.pkl')
joblib.dump({'employment': le_employment, 'loan_type': le_loan_type, 'features': features}, 'models/encoders.pkl')

print('\nModels saved successfully!')
