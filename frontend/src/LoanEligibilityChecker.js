import React, { useState } from 'react';

export default function LoanEligibilityChecker({ setActiveTab }) {
  const [step, setStep] = useState(1);
  const [loading, setLoading] = useState(false);
  const [results, setResults] = useState(null);
  const [error, setError] = useState(null);

  // Form state
  const [formData, setFormData] = useState({
    // Basic Info
    loanType: 'Personal Loan',
    loanAmount: '',
    tenure: '',
    
    // Quick Check Fields
    annualIncome: '',
    cibilScore: '',
    existingEMI: '',
    
    // Full Application Fields (optional)
    fullName: '',
    email: '',
    mobile: '',
    panNumber: '',
    aadhaarLast4: '',
    dateOfBirth: '',
    employmentType: 'Salaried',
    monthlyIncome: '',
    companyName: '',
  });

  const handleInputChange = (e) => {
    const { name, value } = e.target;
    setFormData(prev => ({ ...prev, [name]: value }));
  };

  const handleQuickCheck = async () => {
    setLoading(true);
    setError(null);
    
    try {
      const response = await fetch('http://localhost:8000/api/loan/quick-check', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          annual_income: parseInt(formData.annualIncome),
          cibil_score: parseInt(formData.cibilScore),
          existing_emi: parseInt(formData.existingEMI || 0),
          loan_amount: parseInt(formData.loanAmount),
          loan_type: formData.loanType
        })
      });

      const data = await response.json();
      
      if (response.ok) {
        setResults(data);
        setStep(3);
      } else {
        setError(data.detail || 'Failed to check eligibility');
      }
    } catch (err) {
      setError('Unable to connect to server. Please ensure the backend is running.');
    } finally {
      setLoading(false);
    }
  };

  const resetForm = () => {
    setStep(1);
    setResults(null);
    setError(null);
    setFormData({
      loanType: 'Personal Loan',
      loanAmount: '',
      tenure: '',
      annualIncome: '',
      cibilScore: '',
      existingEMI: '',
      fullName: '',
      email: '',
      mobile: '',
      panNumber: '',
      aadhaarLast4: '',
      dateOfBirth: '',
      employmentType: 'Salaried',
      monthlyIncome: '',
      companyName: '',
    });
  };

  return (
    <div className="eligibility-checker">
      <div className="checker-container">
        {/* Back Button */}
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

        {/* Progress Bar */}
        {step < 3 && (
          <div className="progress-bar">
            <div className={`progress-step ${step >= 1 ? 'active' : ''}`}>
              <div className="step-number">1</div>
              <div className="step-label">Loan Details</div>
            </div>
            <div className="progress-line"></div>
            <div className={`progress-step ${step >= 2 ? 'active' : ''}`}>
              <div className="step-number">2</div>
              <div className="step-label">Your Info</div>
            </div>
            <div className="progress-line"></div>
            <div className={`progress-step ${step >= 3 ? 'active' : ''}`}>
              <div className="step-number">3</div>
              <div className="step-label">Results</div>
            </div>
          </div>
        )}

        {/* Error Message */}
        {error && (
          <div className="error-message">
            <span className="error-icon">⚠️</span>
            {error}
            <button className="close-error" onClick={() => setError(null)}>×</button>
          </div>
        )}

        {/* Step 1: Loan Details */}
        {step === 1 && (
          <div className="form-step">
            <h2>What type of loan do you need?</h2>
            
            <div className="loan-type-selector">
              {['Personal Loan', 'Home Loan', 'Education Loan', 'Business Loan', 'Vehicle Loan', 'Gold Loan'].map(type => (
                <button
                  key={type}
                  className={`loan-type-btn ${formData.loanType === type ? 'selected' : ''}`}
                  onClick={() => setFormData(prev => ({ ...prev, loanType: type }))}
                >
                  <span className="loan-type-icon">
                    {type === 'Personal Loan' && '💰'}
                    {type === 'Home Loan' && '🏠'}
                    {type === 'Education Loan' && '🎓'}
                    {type === 'Business Loan' && '💼'}
                    {type === 'Vehicle Loan' && '🚗'}
                    {type === 'Gold Loan' && '🪙'}
                  </span>
                  {type}
                </button>
              ))}
            </div>

            <div className="form-group">
              <label>Loan Amount (₹)</label>
              <input
                type="number"
                name="loanAmount"
                value={formData.loanAmount}
                onChange={handleInputChange}
                placeholder="e.g., 500000"
                className="form-input"
              />
            </div>

            <div className="form-group">
              <label>Loan Tenure (months)</label>
              <select
                name="tenure"
                value={formData.tenure}
                onChange={handleInputChange}
                className="form-select"
              >
                <option value="">Select tenure</option>
                <option value="12">12 months (1 year)</option>
                <option value="24">24 months (2 years)</option>
                <option value="36">36 months (3 years)</option>
                <option value="48">48 months (4 years)</option>
                <option value="60">60 months (5 years)</option>
                <option value="84">84 months (7 years)</option>
                <option value="120">120 months (10 years)</option>
                <option value="180">180 months (15 years)</option>
                <option value="240">240 months (20 years)</option>
              </select>
            </div>

            <div className="form-actions">
              <button 
                className="btn-primary"
                onClick={() => setStep(2)}
                disabled={!formData.loanAmount || !formData.tenure}
              >
                Next: Your Information →
              </button>
            </div>
          </div>
        )}

        {/* Step 2: Personal Info */}
        {step === 2 && (
          <div className="form-step">
            <h2>Tell us about yourself</h2>
            
            <div className="form-group">
              <label>Annual Income (₹)</label>
              <input
                type="number"
                name="annualIncome"
                value={formData.annualIncome}
                onChange={handleInputChange}
                placeholder="e.g., 600000"
                className="form-input"
              />
              <small className="form-help">Your total yearly income before taxes</small>
            </div>

            <div className="form-group">
              <label>CIBIL Score</label>
              <input
                type="number"
                name="cibilScore"
                value={formData.cibilScore}
                onChange={handleInputChange}
                placeholder="e.g., 750"
                min="300"
                max="900"
                className="form-input"
              />
              <small className="form-help">Score between 300-900 (Higher is better)</small>
            </div>

            <div className="form-group">
              <label>Existing Monthly EMIs (₹)</label>
              <input
                type="number"
                name="existingEMI"
                value={formData.existingEMI}
                onChange={handleInputChange}
                placeholder="e.g., 10000 (or 0)"
                className="form-input"
              />
              <small className="form-help">Total EMI you're already paying (Enter 0 if none)</small>
            </div>

            <div className="form-actions">
              <button 
                className="btn-secondary"
                onClick={() => setStep(1)}
              >
                ← Back
              </button>
              <button 
                className="btn-primary"
                onClick={handleQuickCheck}
                disabled={!formData.annualIncome || !formData.cibilScore || loading}
              >
                {loading ? 'Checking...' : 'Check Eligibility ✓'}
              </button>
            </div>

            <div className="info-box">
              <strong>🔒 Your data is secure</strong>
              <p>We use bank-level encryption to protect your information</p>
            </div>
          </div>
        )}

        {/* Step 3: Results */}
        {step === 3 && results && (
          <div className="results-step">
            {/* Back Button */}
            <button 
              className="back-button-top"
              onClick={() => setStep(2)}
              title="Go back"
            >
              ← Back
            </button>

            <div className="results-header">
              <div className={`eligibility-badge ${results.is_eligible ? 'eligible' : 'not-eligible'}`}>
                {results.is_eligible ? '✓ Eligible' : '✗ Not Eligible'}
              </div>
              <h2>{results.is_eligible ? 'Great News!' : 'Sorry'}</h2>
              <p className="results-message">{results.message}</p>
            </div>

            {/* Key Metrics */}
            <div className="results-metrics">
              <div className="metric-card">
                <div className="metric-label">Approval Probability</div>
                <div className="metric-value">{results.approval_probability}%</div>
                <div className="metric-badge">{results.credit_rating || 'N/A'}</div>
              </div>
              <div className="metric-card">
                <div className="metric-label">Est. Interest Rate</div>
                <div className="metric-value">{results.estimated_interest_rate}%</div>
                <div className="metric-sublabel">per annum</div>
              </div>
              <div className="metric-card">
                <div className="metric-label">Est. Monthly EMI</div>
                <div className="metric-value">₹{results.estimated_emi?.toLocaleString('en-IN')}</div>
                <div className="metric-sublabel">for 5 years</div>
              </div>
              <div className="metric-card">
                <div className="metric-label">FOIR Status</div>
                <div className="metric-value">{results.foir}%</div>
                <div className="metric-badge">{results.foir_status || 'N/A'}</div>
              </div>
            </div>

            {/* Eligible Lenders Count */}
            {results.eligible_lenders_count > 0 && (
              <div className="lenders-info">
                <h3>🏦 {results.eligible_lenders_count} Lender{results.eligible_lenders_count > 1 ? 's' : ''} Available</h3>
                <p>You can compare offers from multiple lenders in the full application</p>
              </div>
            )}

            {/* Recommendation */}
            <div className="recommendation-box">
              <h3>💡 Recommendation</h3>
              <p>{results.recommendation}</p>
            </div>

            {/* Next Steps */}
            {results.next_steps && results.next_steps.length > 0 && (
              <div className="next-steps-section">
                <h3>📋 {results.is_eligible ? 'Next Steps' : 'How to Improve'}</h3>
                <ul className="steps-list">
                  {results.next_steps.map((step, index) => (
                    <li key={index}>{step}</li>
                  ))}
                </ul>
              </div>
            )}

            {/* Legacy support for old format */}
            {results.eligible && results.eligible_lenders && results.eligible_lenders.length > 0 && (
              <div className="lenders-results">
                <h3>Available Lenders ({results.eligible_lenders.length})</h3>
                
                <div className="lenders-list">
                  {results.eligible_lenders.map((lender, index) => (
                    <div key={index} className="lender-card">
                      <div className="lender-header">
                        <h4>{lender.lender_name}</h4>
                        <div className="lender-type-badge">{lender.lender_type}</div>
                      </div>
                      
                      <div className="lender-details">
                        <div className="detail-row">
                          <span className="detail-label">Interest Rate:</span>
                          <span className="detail-value highlight">{lender.interest_rate}% p.a.</span>
                        </div>
                        <div className="detail-row">
                          <span className="detail-label">Monthly EMI:</span>
                          <span className="detail-value">₹{lender.estimated_emi?.toLocaleString('en-IN')}</span>
                        </div>
                        <div className="detail-row">
                          <span className="detail-label">Approval Probability:</span>
                          <span className="detail-value">{lender.approval_probability}%</span>
                        </div>
                        <div className="detail-row">
                          <span className="detail-label">Max Eligible Amount:</span>
                          <span className="detail-value">₹{lender.max_eligible_amount?.toLocaleString('en-IN')}</span>
                        </div>
                      </div>

                      {lender.approval_probability >= 70 && (
                        <div className="recommended-badge">⭐ Recommended</div>
                      )}
                    </div>
                  ))}
                </div>
              </div>
            )}

            {results.insights && results.insights.length > 0 && (
              <div className="insights-section">
                <h3>💡 Insights & Tips</h3>
                <ul className="insights-list">
                  {results.insights.map((insight, index) => (
                    <li key={index}>{insight}</li>
                  ))}
                </ul>
              </div>
            )}

            <div className="form-actions">
              <button className="btn-primary" onClick={resetForm}>
                Check Another Loan
              </button>
            </div>

            <div className="disclaimer-box">
              <strong>⚠️ Important Note:</strong>
              <p>
                These are indicative results based on the information provided. 
                Final loan approval depends on complete documentation and lender's 
                internal policies. This is not a guaranteed loan offer.
              </p>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
