# 🏦 mantraGuru - AI-Powered Loan Platform

**Microsoft Hackathon Project** | Powered by game of codes

An intelligent loan eligibility platform featuring **Yoursaathi AI Assistant** with voice interaction, machine learning predictions, and comprehensive loan management for Indian banks and NBFCs.

![Platform](https://img.shields.io/badge/Platform-Web-blue)
![Backend](https://img.shields.io/badge/Backend-FastAPI-009688)
![Frontend](https://img.shields.io/badge/Frontend-React-61DAFB)
![AI](https://img.shields.io/badge/AI-ML%20Powered-purple)

## 🌟 Features

### 🤖 Yoursaathi AI Assistant
- **Conversational AI** with 23+ intent patterns
- **Voice Interaction** with Web Speech API
- **8-Step Data Collection Flow** for eligibility checks
- **Bilingual Support** (English & Hindi)
- **EMI Calculator** with real-time calculations
- **Context-Aware Responses** with conversation history

### 💰 Loan Types Supported
- **Personal Loan** - Up to ₹50 Lakhs
- **Home Loan** - Up to ₹5 Crores
- **Education Loan** - Up to ₹1 Crore
- **Business Loan** - Up to ₹5 Crores
- **Vehicle Loan** - Up to ₹1 Crore
- **Gold Loan** - Up to ₹1 Crore

### 🎯 ML-Powered Predictions
- **3 Ensemble Models**: Logistic Regression, Random Forest, Gradient Boosting
- **96%+ Accuracy** on 50,000+ training samples
- **Real-time Eligibility Checks**
- **Intelligent Risk Assessment**

### 🏦 Multi-Lender Support
- **15+ Banks & NBFCs** including:
  - Public Banks (SBI, PNB, Bank of Baroda)
  - Private Banks (HDFC, ICICI, Axis)
  - Small Finance Banks (AU SFB, Ujjivan)
  - NBFCs (Bajaj Finserv, Tata Capital, Muthoot Finance)

### 🔐 Security & Compliance
- **RBI Compliant** loan assessment
- **7-Layer Fraud Detection**
- **KYC Validation** with Aadhaar & PAN
- **Audit Logging** for all transactions
- **Data Encryption** and privacy protection

## 🚀 Tech Stack

### Backend
- **FastAPI** - High-performance Python web framework
- **scikit-learn** - Machine learning models
- **Pydantic** - Data validation
- **Python 3.14+** - Latest Python features

### Frontend
- **React 18** - Modern UI library
- **Web Speech API** - Voice interaction
- **CSS3** - Responsive design with animations
- **Fetch API** - RESTful communication

### ML/AI
- **Logistic Regression** - 94.43% accuracy
- **Random Forest** - 96.24% accuracy
- **Gradient Boosting** - 96.33% accuracy
- **Ensemble Prediction** - Weighted voting

## 📁 Project Structure

```
project-silk-ai/
├── backend/
│   ├── agents/
│   │   ├── master_agent.py
│   │   ├── underwriting_agent.py
│   │   ├── sales_agent.py
│   │   └── customer_insights_agent.py
│   ├── api/
│   │   └── routes.py              # FastAPI endpoints
│   ├── models/
│   │   └── schemas.py             # Pydantic models
│   ├── services/
│   │   ├── jarvis_assistant.py   # Yoursaathi AI
│   │   ├── ml_model_loader.py    # ML predictions
│   │   ├── eligibility_engine.py # Loan eligibility
│   │   ├── fraud_detection.py    # Fraud checks
│   │   └── voice_service.py      # Voice settings
│   └── main.py                    # FastAPI app
├── frontend/
│   ├── src/
│   │   ├── App.js                 # Main React app
│   │   ├── JarvisChat.js          # Yoursaathi UI
│   │   ├── LoanEligibilityChecker.js
│   │   ├── App.css
│   │   └── JarvisChat.css
│   └── public/
└── README.md
```

## 🛠️ Installation & Setup

### Prerequisites
- Python 3.8+
- Node.js 14+
- npm or yarn

### Backend Setup

1. **Navigate to backend directory**
```bash
cd backend
```

2. **Create virtual environment**
```bash
python -m venv venv
venv\Scripts\activate  # Windows
source venv/bin/activate  # Linux/Mac
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Run the server**
```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

Backend will be available at: `http://localhost:8000`

### Frontend Setup

1. **Navigate to frontend directory**
```bash
cd frontend
```

2. **Install dependencies**
```bash
npm install
```

3. **Start development server**
```bash
npm start
```

Frontend will be available at: `http://localhost:3000`

## 🎮 Usage

### 1. Check Loan Eligibility
- Click **"Check Eligibility"** button
- Select your loan type
- Enter loan amount and tenure
- Provide income, CIBIL score, and existing EMI
- Get instant eligibility results from multiple lenders

### 2. Chat with Yoursaathi
- Click the purple chat bubble in bottom-right
- Say "Hello" or type your question
- Enable voice by clicking the microphone icon
- Ask about loans, eligibility, EMI calculations, etc.

### 3. Compare Loan Types
- Scroll to "Available Loan Types" section
- Click any loan card to see detailed information
- Read bilingual descriptions (English & Hindi)
- Compare features, rates, and benefits

## 🔧 API Endpoints

### Yoursaathi Assistant
- `POST /api/yoursaathi/chat` - Chat with AI assistant
- `GET /api/yoursaathi/conversation/{user_id}` - Get conversation history
- `DELETE /api/yoursaathi/conversation/{user_id}` - Reset conversation
- `GET /api/yoursaathi/voice/languages` - Get supported languages

### Loan Services
- `POST /api/loan/quick-check` - Quick eligibility check
- `POST /api/loan/full-application` - Full loan application
- `POST /api/loan/emi-calculator` - Calculate EMI

### Lender Services
- `GET /api/lenders` - Get all lenders
- `GET /api/lenders/compare` - Compare lender offers

## 🎨 Key Features Explained

### Yoursaathi AI Assistant
- **23 Intent Patterns**: greeting, loan_inquiry, eligibility_check, emi_calculation, etc.
- **8-Step Data Collection**: name → DOB → employment → income → CIBIL → loan type → amount → existing EMI
- **Smart Responses**: Context-aware replies with suggestions
- **Voice Support**: Pitch 1.2, Rate 1.15 for friendly tone

### ML Models
- **Training Data**: 50,000 synthetic loan applications
- **Features**: income, CIBIL, employment, age, loan amount, tenure, existing EMI
- **Ensemble Method**: LR (30%), RF (40%), GB (30%)
- **Automatic Fallback**: Rule-based system if models unavailable

### Fraud Detection
- **Income Fraud**: Unrealistic income claims
- **Document Fraud**: Invalid PAN/Aadhaar patterns
- **Behavior Fraud**: Suspicious application patterns
- **Identity Fraud**: Multiple applications detection

## 🤝 Contributing

This is a hackathon project. Contributions, suggestions, and feedback are welcome!

1. Fork the repository
2. Create feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open Pull Request

## 📝 License

This project is created for the Microsoft Hackathon.

## 👥 Team

**Powered by game of codes**

## 📧 Contact

For questions or support, please open an issue in the repository.

---

**⚠️ Disclaimer**: This is a demo platform created for hackathon purposes. Results are for informational purposes only. Always consult with financial advisors for actual loan decisions.

---

Made with ❤️ for Microsoft Hackathon | © 2025 mantraGuru
