import React, { useState } from 'react';
import LoanEligibilityChecker from './LoanEligibilityChecker';
import JarvisChat from './JarvisChat';
import './App.css';

export default function App() {
  const [activeTab, setActiveTab] = useState('home');

  return (
    <div className="app-container">
      {/* Header */}
      <header className="app-header">
        <div className="header-content">
          <div className="logo">
            <span className="logo-icon">🏦</span>
            <span className="logo-text">mantraGuru</span>
          </div>
          <nav className="nav-menu">
            <button 
              className={`nav-btn ${activeTab === 'home' ? 'active' : ''}`}
              onClick={() => setActiveTab('home')}
            >
              Home
            </button>
            <button 
              className={`nav-btn ${activeTab === 'check' ? 'active' : ''}`}
              onClick={() => setActiveTab('check')}
            >
              Check Eligibility
            </button>
            <button 
              className={`nav-btn ${activeTab === 'about' ? 'active' : ''}`}
              onClick={() => setActiveTab('about')}
            >
              About
            </button>
          </nav>
        </div>
      </header>

      {/* Main Content */}
      <main className="main-content">
        {activeTab === 'home' && <HomePage setActiveTab={setActiveTab} />}
        {activeTab === 'check' && <LoanEligibilityChecker setActiveTab={setActiveTab} />}
        {activeTab === 'about' && <AboutPage setActiveTab={setActiveTab} />}
      </main>

      {/* Yoursaathi AI Assistant - Available on all pages */}
      <JarvisChat />

      {/* Footer */}
      <footer className="app-footer">
        <div className="footer-content">
          <p>© 2025 mantraGuru | Powered by game of codes | RBI Compliant</p>
          <p className="footer-disclaimer">
            ⚠️ This is a demo platform. Results are for informational purposes only.
          </p>
        </div>
      </footer>
    </div>
  );
}

// Home Page Component
function HomePage({ setActiveTab }) {
  const [expandedLoan, setExpandedLoan] = useState(null);

  const loanDetails = {
    personal: {
      title: "Personal Loan",
      icon: "💰",
      amount: "Up to ₹50 Lakhs",
      english: "Quick personal loans for any purpose - wedding, medical, travel, or debt consolidation. Minimal documentation required with fast approval within 24-48 hours. Flexible tenure ranging from 1-5 years with competitive interest rates starting from 10.5% per annum. No collateral needed for loans up to ₹15 lakhs. Instant disbursal after approval with prepayment options available.",
      hindi: "किसी भी उद्देश्य के लिए त्वरित व्यक्तिगत ऋण - शादी, चिकित्सा, यात्रा या ऋण समेकन। 24-48 घंटे के भीतर तेज़ स्वीकृति के साथ न्यूनतम दस्तावेज़ीकरण की आवश्यकता। 10.5% प्रति वर्ष से शुरू होने वाली प्रतिस्पर्धी ब्याज दरों के साथ 1-5 साल की लचीली अवधि। ₹15 लाख तक के ऋण के लिए कोई संपार्श्विक की आवश्यकता नहीं। स्वीकृति के बाद तत्काल वितरण और पूर्व भुगतान विकल्प उपलब्ध।"
    },
    home: {
      title: "Home Loan",
      icon: "🏠",
      amount: "Up to ₹5 Crores",
      english: "Fulfill your dream of owning a home with our comprehensive home loan solutions. Available for purchase, construction, renovation, or home improvement. Special interest rates for women borrowers and first-time home buyers. Extended tenure up to 30 years with interest rates starting from 8.5% per annum. Tax benefits available under Section 80C (principal repayment) and Section 24(b) (interest payment). Balance transfer facilities available.",
      hindi: "हमारे व्यापक होम लोन समाधानों के साथ अपने घर के मालिक होने के सपने को पूरा करें। खरीद, निर्माण, नवीनीकरण या घर सुधार के लिए उपलब्ध। महिला उधारकर्ताओं और पहली बार घर खरीदारों के लिए विशेष ब्याज दरें। 8.5% प्रति वर्ष से शुरू होने वाली ब्याज दरों के साथ 30 साल तक की विस्तारित अवधि। धारा 80C (मूलधन पुनर्भुगतान) और धारा 24(b) (ब्याज भुगतान) के तहत कर लाभ उपलब्ध। बैलेंस ट्रांसफर सुविधाएं उपलब्ध।"
    },
    education: {
      title: "Education Loan",
      icon: "🎓",
      amount: "Up to ₹1 Crore",
      english: "Invest in your future with education loans for Indian and international studies. Comprehensive coverage includes tuition fees, accommodation, books, equipment, and travel expenses. Moratorium period available during course duration plus 1 year or 6 months after getting a job. Interest rates starting from 9% per annum. No collateral required for loans up to ₹7.5 lakhs. Co-applicant support available for higher amounts.",
      hindi: "भारतीय और अंतर्राष्ट्रीय अध्ययन के लिए शिक्षा ऋण के साथ अपने भविष्य में निवेश करें। व्यापक कवरेज में ट्यूशन फीस, आवास, किताबें, उपकरण और यात्रा खर्च शामिल हैं। पाठ्यक्रम अवधि के दौरान प्लस 1 वर्ष या नौकरी मिलने के 6 महीने बाद अधिस्थगन अवधि उपलब्ध। 9% प्रति वर्ष से शुरू होने वाली ब्याज दरें। ₹7.5 लाख तक के ऋण के लिए कोई संपार्श्विक आवश्यक नहीं। उच्च राशि के लिए सह-आवेदक सहायता उपलब्ध।"
    },
    business: {
      title: "Business Loan",
      icon: "💼",
      amount: "Up to ₹5 Crores",
      english: "Grow your business with working capital and expansion loans designed for MSMEs, startups, and established businesses. Quick disbursal within 7 working days with minimal documentation. Flexible repayment options including daily, weekly, or monthly EMI. Interest rates starting from 11% per annum. Collateral-free options available for creditworthy borrowers. Special schemes for women entrepreneurs and manufacturing units.",
      hindi: "MSME, स्टार्टअप और स्थापित व्यवसायों के लिए डिज़ाइन किए गए कार्यशील पूंजी और विस्तार ऋण के साथ अपने व्यवसाय को बढ़ाएं। न्यूनतम दस्तावेज़ीकरण के साथ 7 कार्य दिवसों के भीतर त्वरित वितरण। दैनिक, साप्ताहिक या मासिक EMI सहित लचीले पुनर्भुगतान विकल्प। 11% प्रति वर्ष से शुरू होने वाली ब्याज दरें। साख योग्य उधारकर्ताओं के लिए संपार्श्विक-मुक्त विकल्प उपलब्ध। महिला उद्यमियों और विनिर्माण इकाइयों के लिए विशेष योजनाएं।"
    },
    vehicle: {
      title: "Vehicle Loan",
      icon: "🚗",
      amount: "Up to ₹1 Crore",
      english: "Drive your dream vehicle with loans for cars, bikes, and commercial vehicles. Finance up to 90% of the vehicle on-road price. Extended tenure up to 7 years with interest rates starting from 8.7% per annum. Quick approval with same-day disbursal facility. Zero foreclosure charges after 6 months of EMI payment. Insurance bundling options available with attractive premiums.",
      hindi: "कार, बाइक और वाणिज्यिक वाहनों के लिए ऋण के साथ अपने सपनों का वाहन चलाएं। वाहन की ऑन-रोड कीमत का 90% तक वित्तपोषण करें। 8.7% प्रति वर्ष से शुरू होने वाली ब्याज दरों के साथ 7 साल तक की विस्तारित अवधि। उसी दिन वितरण सुविधा के साथ त्वरित स्वीकृति। EMI भुगतान के 6 महीने के बाद शून्य फोरक्लोज़र शुल्क। आकर्षक प्रीमियम के साथ बीमा बंडलिंग विकल्प उपलब्ध।"
    },
    gold: {
      title: "Gold Loan",
      icon: "🪙",
      amount: "Up to ₹1 Crore",
      english: "Instant loans against gold jewelry, coins, and bars. Get up to 75% of the current market value of your gold. Attractive interest rates starting from 7.35% per annum. Flexible repayment options - pay interest monthly or at maturity. Safe and secure gold storage in bank lockers with comprehensive insurance. No CIBIL score check required. Quick disbursal within 30 minutes.",
      hindi: "सोने के आभूषण, सिक्कों और बार के बदले तत्काल ऋण। अपने सोने के वर्तमान बाजार मूल्य का 75% तक प्राप्त करें। 7.35% प्रति वर्ष से शुरू होने वाली आकर्षक ब्याज दरें। लचीले पुनर्भुगतान विकल्प - मासिक या परिपक्वता पर ब्याज का भुगतान करें। व्यापक बीमा के साथ बैंक लॉकर में सुरक्षित और सुरक्षित सोने का भंडारण। कोई CIBIL स्कोर जांच की आवश्यकता नहीं। 30 मिनट के भीतर त्वरित वितरण।"
    }
  };

  const toggleLoanDetails = (loanType) => {
    setExpandedLoan(expandedLoan === loanType ? null : loanType);
  };

  return (
    <div className="home-page">
      {/* Hero Section */}
      <section className="hero-section">
        <div className="hero-content">
          <h1 className="hero-title">
            Find Your Perfect Loan in <span className="gradient-text">Minutes</span>
          </h1>
          <p className="hero-subtitle">
            AI-powered loan eligibility checker for 10+ Indian banks and NBFCs
          </p>
          <button 
            className="cta-button"
            onClick={() => setActiveTab('check')}
          >
            Check Eligibility Now →
          </button>
          
          <button 
            className="cta-button secondary-button"
            onClick={() => window.open('https://web.umang.gov.in/landing/department/cibil.html', '_blank')}
            style={{ marginLeft: '15px', background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)' }}
          >
            Check Your CIBIL Score 📊
          </button>
        </div>
      </section>

      {/* Features Section */}
      <section className="features-section">
        <h2 className="section-title">Why Choose Us?</h2>
        <div className="features-grid">
          <div 
            className="feature-card clickable" 
            onClick={() => setActiveTab('about')}
            role="button"
            tabIndex={0}
            onKeyPress={(e) => e.key === 'Enter' && setActiveTab('about')}
          >
            <div className="feature-icon">🤖</div>
            <h3>AI-Powered</h3>
            <p>Advanced ML models (LR, RF, XGBoost) for accurate predictions</p>
            <div className="card-hover-hint">Learn More →</div>
          </div>
          <div 
            className="feature-card clickable"
            onClick={() => setActiveTab('about')}
            role="button"
            tabIndex={0}
            onKeyPress={(e) => e.key === 'Enter' && setActiveTab('about')}
          >
            <div className="feature-icon">✅</div>
            <h3>RBI Compliant</h3>
            <p>All checks follow RBI guidelines and NBFC standards</p>
            <div className="card-hover-hint">Learn More →</div>
          </div>
          <div 
            className="feature-card clickable"
            onClick={() => setActiveTab('about')}
            role="button"
            tabIndex={0}
            onKeyPress={(e) => e.key === 'Enter' && setActiveTab('about')}
          >
            <div className="feature-icon">🔒</div>
            <h3>Secure & Private</h3>
            <p>Your data is encrypted and never shared</p>
            <div className="card-hover-hint">Learn More →</div>
          </div>
          <div 
            className="feature-card clickable"
            onClick={() => setActiveTab('check')}
            role="button"
            tabIndex={0}
            onKeyPress={(e) => e.key === 'Enter' && setActiveTab('check')}
          >
            <div className="feature-icon">⚡</div>
            <h3>Instant Results</h3>
            <p>Get loan offers from multiple lenders in seconds</p>
            <div className="card-hover-hint">Try Now →</div>
          </div>
          <div 
            className="feature-card clickable"
            onClick={() => setActiveTab('about')}
            role="button"
            tabIndex={0}
            onKeyPress={(e) => e.key === 'Enter' && setActiveTab('about')}
          >
            <div className="feature-icon">🎯</div>
            <h3>Fraud Detection</h3>
            <p>7-layer fraud detection keeps you safe</p>
            <div className="card-hover-hint">Learn More →</div>
          </div>
          <div 
            className="feature-card clickable"
            onClick={() => setActiveTab('check')}
            role="button"
            tabIndex={0}
            onKeyPress={(e) => e.key === 'Enter' && setActiveTab('check')}
          >
            <div className="feature-icon">📊</div>
            <h3>Compare Lenders</h3>
            <p>Side-by-side comparison of interest rates & EMIs</p>
            <div className="card-hover-hint">Try Now →</div>
          </div>
        </div>
      </section>

      {/* Lenders Section */}
      <section className="lenders-section">
        <h2 className="section-title">Trusted Lenders</h2>
        <div className="lenders-grid">
          <div className="lender-category">
            <h3>🏛️ Public Banks</h3>
            <div className="lender-tags">
              <span className="tag">SBI</span>
              <span className="tag">PNB</span>
              <span className="tag">Bank of Baroda</span>
            </div>
          </div>
          <div className="lender-category">
            <h3>🏢 Private Banks</h3>
            <div className="lender-tags">
              <span className="tag">HDFC Bank</span>
              <span className="tag">ICICI Bank</span>
              <span className="tag">Axis Bank</span>
            </div>
          </div>
          <div className="lender-category">
            <h3>🏦 Small Finance Banks</h3>
            <div className="lender-tags">
              <span className="tag">AU SFB</span>
              <span className="tag">Ujjivan</span>
            </div>
          </div>
          <div className="lender-category">
            <h3>💼 NBFCs</h3>
            <div className="lender-tags">
              <span className="tag">Bajaj Finserv</span>
              <span className="tag">Tata Capital</span>
              <span className="tag">Muthoot Finance</span>
            </div>
          </div>
        </div>
      </section>

      {/* Loan Types Section */}
      <section className="loan-types-section">
        <h2 className="section-title">Available Loan Types</h2>
        <div className="loan-types-grid">
          {Object.entries(loanDetails).map(([key, loan]) => (
            <div 
              key={key}
              className={`loan-type-card ${expandedLoan === key ? 'expanded' : ''}`}
              onClick={() => toggleLoanDetails(key)}
            >
              <div className="loan-icon">{loan.icon}</div>
              <h3>{loan.title}</h3>
              <p className="loan-amount">{loan.amount}</p>
              
              {expandedLoan === key && (
                <div className="loan-details">
                  <div className="loan-detail-section">
                    <h4>📘 English</h4>
                    <p>{loan.english}</p>
                  </div>
                  <div className="loan-detail-section">
                    <h4>📗 हिंदी</h4>
                    <p>{loan.hindi}</p>
                  </div>
                  <button className="details-close-btn">
                    Click anywhere to close
                  </button>
                </div>
              )}
              
              {expandedLoan !== key && (
                <div className="click-hint">Click for details →</div>
              )}
            </div>
          ))}
        </div>
      </section>
    </div>
  );
}

// About Page Component
function AboutPage({ setActiveTab }) {
  return (
    <div className="about-page">
      <div className="about-content">
        <button 
          className="back-button"
          onClick={() => setActiveTab('home')}
          style={{
            marginBottom: '20px',
            padding: '10px 20px',
            background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
            color: 'white',
            border: 'none',
            borderRadius: '8px',
            cursor: 'pointer',
            fontSize: '16px',
            fontWeight: '500',
            display: 'flex',
            alignItems: 'center',
            gap: '8px'
          }}
        >
          ← Back to Home
        </button>
        
        <h1>About mantraGuru</h1>
        
        <div className="about-section">
          <h2>🎯 Our Mission</h2>
          <p>
            To democratize access to credit by providing transparent, AI-powered 
            loan eligibility predictions that help borrowers make informed decisions.
          </p>
        </div>

        <div className="about-section">
          <h2>🤖 Technology Stack</h2>
          <ul>
            <li><strong>Machine Learning:</strong> Hybrid models (Logistic Regression, Random Forest, XGBoost)</li>
            <li><strong>Compliance:</strong> RBI guidelines, FOIR validation, LTV calculations</li>
            <li><strong>Security:</strong> JWT authentication, encrypted data transmission</li>
            <li><strong>Fraud Detection:</strong> 7-layer anomaly detection system</li>
          </ul>
        </div>

        <div className="about-section">
          <h2>✨ Key Features</h2>
          <ul>
            <li>Real-time eligibility checking across 10+ lenders</li>
            <li>Comprehensive KYC validation (PAN, Aadhaar)</li>
            <li>Dynamic interest rate prediction</li>
            <li>EMI calculation and amortization schedules</li>
            <li>Explainable AI with reason codes</li>
            <li>Risk assessment and categorization</li>
          </ul>
        </div>

        <div className="about-section">
          <h2>⚖️ Compliance & Standards</h2>
          <p>
            Our platform strictly adheres to:
          </p>
          <ul>
            <li>Reserve Bank of India (RBI) lending guidelines</li>
            <li>NBFC regulatory framework</li>
            <li>Data protection and privacy laws</li>
            <li>Fair lending practices</li>
          </ul>
        </div>

        <div className="about-section disclaimer">
          <h2>⚠️ Disclaimer</h2>
          <p>
            This is a demonstration platform designed to showcase AI/ML capabilities 
            in the fintech domain. The predictions and recommendations provided are 
            for informational purposes only and should not be considered as actual 
            loan offers or financial advice. Always consult with authorized financial 
            institutions for real loan applications.
          </p>
        </div>
      </div>
    </div>
  );
}
