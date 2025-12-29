`mermaid
flowchart TD
  subgraph Frontend
    UI[React Chat UI]
  end

  subgraph Backend
    EQ[Master Agent (EQ Core)]
    CI[Customer Insights Agent]
    Sales[Sales Agent]
    Verif[Verification Agent]
    UW[Underwriting Agent]
    Sanction[Sanction Letter Agent]
    MockCRM[Mock CRM]
    MockCB[Mock Credit Bureau]
  end

  UI -->|POST /chat| EQ
  EQ --> CI
  EQ --> Sales
  EQ --> Verif
  EQ --> UW
  EQ --> Sanction
  CI --> MockCRM
  Verif --> MockCB
  Sanction -->|writes PDF| /static/sanctions

` 
