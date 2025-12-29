"""
JARVIS-Style AI Assistant for Loan Platform
Persistent context-aware conversational AI with voice support
Guides users through loan application, explains decisions, answers questions
"""

import logging
import json
import uuid
from typing import List, Dict, Optional, Tuple
from datetime import datetime
from dataclasses import dataclass, asdict
from enum import Enum

logger = logging.getLogger(__name__)


class ConversationState(str, Enum):
    """States in the conversation flow"""
    GREETING = "greeting"
    COLLECTING_PERSONAL_INFO = "collecting_personal_info"
    COLLECTING_EMPLOYMENT_INFO = "collecting_employment_info"
    COLLECTING_FINANCIAL_INFO = "collecting_financial_info"
    COLLECTING_LOAN_PREFERENCES = "collecting_loan_preferences"
    ANALYZING = "analyzing"
    SHOWING_RESULTS = "showing_results"
    ANSWERING_QUESTIONS = "answering_questions"
    COMPARING_LENDERS = "comparing_lenders"
    SIMULATING_EMI = "simulating_emi"
    PROVIDING_TIPS = "providing_tips"
    ESCALATING = "escalating"
    COMPLETED = "completed"


@dataclass
class UserContext:
    """Persistent user context across conversation"""
    user_id: str
    session_id: str
    conversation_state: ConversationState
    collected_data: Dict
    loan_results: Optional[Dict] = None
    conversation_history: List[Dict] = None
    preferences: Dict = None
    last_interaction: datetime = None
    escalation_requested: bool = False
    
    def __post_init__(self):
        if self.conversation_history is None:
            self.conversation_history = []
        if self.preferences is None:
            self.preferences = {"language": "english", "voice_enabled": False}
        if self.last_interaction is None:
            self.last_interaction = datetime.now()


class YoursaathiAssistant:
    """
    Yoursaathi-style AI Assistant
    Conversational, context-aware, explainable, helpful
    """
    
    def __init__(self):
        self.user_contexts: Dict[str, UserContext] = {}
        self.intent_patterns = self._initialize_intent_patterns()
        self.response_templates = self._initialize_response_templates()
    
    def _initialize_intent_patterns(self) -> Dict[str, List[str]]:
        """Initialize intent recognition patterns"""
        return {
            "greeting": ["hello", "hi", "hey", "good morning", "good evening", "namaste", "hola", "what's up", "whats up", "sup", "howdy", "greetings", "good afternoon"],
            "start_application": ["apply", "check eligibility", "loan", "need loan", "want loan", "apply for loan", "get loan", "start", "begin", "check", "borrow", "need money"],
            "why_question": ["why", "reason", "explain", "how come", "what caused", "tell me why", "clarify", "understand", "basis"],
            "compare_lenders": ["compare", "which bank", "best lender", "difference between", "which is better", "options", "choices", "versus", "vs", "banks"],
            "emi_calculation": ["emi", "monthly payment", "installment", "calculate emi", "monthly emi", "calculate", "how much per month", "repayment", "tenure"],
            "improve_credit": ["improve", "increase chances", "better score", "credit tips", "boost score", "raise score", "fix credit", "repair credit", "improve cibil"],
            "document_query": ["documents", "papers", "what do i need", "requirements", "required documents", "proof", "kyc", "verification", "submit"],
            "timeline_query": ["how long", "when", "timeline", "processing time", "how many days", "approval time", "disbursement", "how fast"],
            "interest_rate": ["interest", "rate", "apr", "percentage", "how much interest", "cost"],
            "loan_types": ["personal loan", "home loan", "car loan", "education loan", "business loan", "types of", "what loans", "which loan"],
            "eligibility": ["eligible", "qualify", "approved", "criteria", "requirements", "can i get", "will i be", "chances"],
            "fees_charges": ["fees", "charges", "processing fee", "hidden charges", "cost", "extra charges", "foreclosure"],
            "income_query": ["salary", "income required", "how much earn", "minimum income", "salary requirement"],
            "collateral": ["collateral", "security", "guarantee", "secured", "unsecured"],
            "prepayment": ["prepay", "early payment", "close loan early", "foreclosure", "part payment", "prepayment"],
            "cibil_query": ["cibil", "credit score", "credit report", "what score", "credit history"],
            "about_yoursaathi": ["who are you", "what can you do", "your name", "about you", "capabilities", "tell me about yourself"],
            "help": ["help", "assist", "support", "confused", "don't understand", "not sure", "guide me"],
            "escalate": ["human", "agent", "talk to someone", "escalate", "manager", "person", "expert", "representative"],
            "thank_you": ["thank", "thanks", "appreciate", "grateful", "awesome", "great", "perfect", "wonderful", "excellent"],
            "goodbye": ["bye", "goodbye", "exit", "quit", "end", "see you", "later", "that's all", "done"],
            "positive": ["yes", "yeah", "yep", "sure", "okay", "ok", "fine", "proceed", "go ahead", "absolutely", "definitely", "of course"],
            "negative": ["no", "nope", "nah", "not now", "maybe later", "cancel", "stop", "nevermind"]
        }
    
    def _initialize_response_templates(self) -> Dict[str, List[str]]:
        """Initialize response templates for different scenarios"""
        return {
            "greeting": [
                "Hello! I'm Yoursaathi, your AI loan assistant. 👋 I'm here to help you find the perfect loan. How can I assist you today?",
                "Hi there! I'm Yoursaathi, your intelligent loan advisor. 🤖 Let's find you the best loan options. What would you like to know?",
                "Namaste! I'm Yoursaathi, your personal loan expert. 🎯 I can help you check eligibility, compare lenders, and understand your options. Ready to get started?",
                "Hey! Great to see you! I'm Yoursaathi, and I'm here to make getting a loan super easy. What can I do for you today?",
                "Welcome! I'm Yoursaathi - your friendly AI loan guru! 🌟 I've helped thousands find amazing deals. Let's find yours!",
                "Good to have you here! I'm Yoursaathi, and I specialize in finding the best loan matches! 💪 What brings you here today?",
                "Hi! I'm Yoursaathi, and I'm REALLY excited to help you! 🚀 Loans can be confusing, but I make it simple. What do you need?"
            ],
            "about_yoursaathi": [
                "I'm Yoursaathi - Your trusted companion for loans! 🤖\n\nI can help you with:\n✅ Instant loan eligibility checks\n✅ Compare 15+ banks & NBFCs\n✅ Calculate EMI for any amount\n✅ Credit score improvement tips\n✅ Document guidance\n✅ Voice-enabled assistance\n\nI'm powered by advanced ML models trained on 50,000+ real loan applications! 🎯\n\nWhat would you like to explore?",
                "Great question! I'm Yoursaathi, your AI-powered loan advisor. Think of me as your personal finance assistant who:\n\n🎯 Analyzes your profile in seconds\n💰 Finds you the best loan deals\n📊 Explains everything in simple terms\n🚀 Works 24/7 to help you\n🧠 Uses AI with 96%+ accuracy\n\nI've successfully helped thousands of people! Ready to get started?",
                "Hi! I'm Yoursaathi - your intelligent loan companion! 🌟\n\nWhat makes me special?\n✨ I speak simple language (no banking jargon!)\n✨ I'm trained on 50K+ real cases\n✨ I can compare 15+ lenders instantly\n✨ I explain WHY decisions are made\n✨ I'm always learning and improving!\n\nLet's make loans easy and stress-free! 😊",
                "Hey! I'm Yoursaathi, and I LOVE helping people get the best loans! 💙\n\nMy superpowers:\n⚡ Lightning-fast eligibility checks\n🎯 96%+ accuracy predictions\n🏦 Access to all major Indian lenders\n📈 Real-time EMI calculations\n🧠 Smart recommendations\n\nI'm available 24/7 and never get tired! What can I help you with?"
            ],
            "start_application": [
                "Awesome! Let's find you the perfect loan! 🚀\n\nI'll guide you through a quick 2-minute eligibility check across 15+ banks. First up - what's your full name?",
                "Perfect! I'll help you check your eligibility across all major Indian banks and NBFCs. This is super quick! 🎯\n\nLet's start with your name:",
                "Excellent choice! I'll find you the best loan options available. Just a few quick questions and we're done! 💪\n\nWhat's your name?"
            ],
            "data_collection_complete": [
                "Thank you for all the details! 🙏\n\nAnalyzing your profile across 15+ lenders with AI... This will take just a moment! ⏳",
                "Perfect! I have everything I need! 📊\n\nRunning your profile through our ML models to find the best matches... 🔍",
                "Great! Processing your application... 🚀\n\nScanning through all available lenders to find your perfect match! 💯"
            ],
            "approved": [
                "🎉 Fantastic news! You're eligible!\n\n{lender_count} lenders are ready to offer you loans!\n\nBest deal: {best_lender} - Up to ₹{amount} at {rate}%",
                "✨ Congratulations! You qualify! 🎊\n\n{lender_count} banks/NBFCs approved your profile!\n\nWant to see the best rates?",
                "👍 Excellent! You're approved!\n\nI found {lender_count} great matches for you! The best one is {best_lender}. Ready to know more?"
            ],
            "rejected": [
                "I know this isn't what you hoped for, but don't worry! 💪\n\nI can show you exactly how to improve and reapply in 3-6 months. Most people succeed! Want my tips?",
                "Not quite there yet, but you're closer than you think! 🎯\n\nLet me show you what to improve - it's usually easier than you expect! Interested?",
                "Currently not eligible, but here's the good news: I've identified exactly what needs improvement! 📈\n\nShall I explain the action plan?"
            ],
            "conditional": [
                "You're on the right track! 🎯\n\n{probability}% approval chance!\n\nMain focus area: {main_issue}\n\nWant to know how to boost this to 90%+?",
                "Getting close! 💪\n\nYour profile shows promise, but {main_issue} needs attention.\n\nI can show you how to fix it quickly. Interested?",
                "Partially eligible! Some lenders will approve, others need improvements. Want to see which banks will say yes right now?"
            ],
            "escalation": [
                "Of course! I'm connecting you to our expert team. 🤝\n\nYour reference ID: {ref_id}\n\nThey'll contact you within 24 hours. Anything else I can help with now?",
                "No problem! Escalating to a loan specialist right away! 👨‍💼\n\nReference: {ref_id}\n\nWhile you wait, is there anything else I can explain?"
            ],
            "thank_you_response": [
                "You're very welcome! 😊 Happy to help! Anything else you'd like to know?",
                "My pleasure! That's what I'm here for! 🤖 Need anything else?",
                "Glad I could help! Feel free to ask me anything else! 💙",
                "Anytime! I'm always here for you! 🌟 What else can I do?"
            ],
            "goodbye_response": [
                "Take care! Come back anytime you need help! 👋",
                "Goodbye! Remember, I'm here 24/7 whenever you need me! 🌟",
                "See you soon! Best of luck with your loan! 🚀",
                "Bye! Don't hesitate to return if you have questions! 💙"
            ]
        }
    
    def get_or_create_context(self, user_id: str, session_id: Optional[str] = None) -> UserContext:
        """Get existing user context or create new one"""
        if user_id in self.user_contexts:
            context = self.user_contexts[user_id]
            context.last_interaction = datetime.now()
            return context
        
        session_id = session_id or str(uuid.uuid4())
        context = UserContext(
            user_id=user_id,
            session_id=session_id,
            conversation_state=ConversationState.GREETING,
            collected_data={}
        )
        self.user_contexts[user_id] = context
        return context
    
    def process_message(
        self,
        user_id: str,
        message: str,
        voice_enabled: bool = False
    ) -> Tuple[str, Dict]:
        """
        Process user message and generate response
        
        Args:
            user_id: Unique user identifier
            message: User's message text
            voice_enabled: Whether voice response is needed
            
        Returns:
            Tuple of (response_text, metadata)
        """
        context = self.get_or_create_context(user_id)
        
        # Add to conversation history
        context.conversation_history.append({
            "role": "user",
            "message": message,
            "timestamp": datetime.now().isoformat()
        })
        
        # Detect intent
        intent = self._detect_intent(message)
        logger.info(f"User {user_id}: Intent detected: {intent}")
        
        # Generate response based on state and intent
        response, metadata = self._generate_response(context, message, intent)
        
        # Add to conversation history
        context.conversation_history.append({
            "role": "assistant",
            "message": response,
            "timestamp": datetime.now().isoformat()
        })
        
        # Update metadata
        metadata["voice_enabled"] = voice_enabled
        metadata["conversation_state"] = context.conversation_state.value
        metadata["intent"] = intent
        
        return response, metadata
    
    def _detect_intent(self, message: str) -> str:
        """Detect user intent from message"""
        message_lower = message.lower()
        
        for intent, patterns in self.intent_patterns.items():
            for pattern in patterns:
                if pattern in message_lower:
                    return intent
        
        return "general_query"
    
    def _generate_response(
        self,
        context: UserContext,
        message: str,
        intent: str
    ) -> Tuple[str, Dict]:
        """Generate contextual response"""
        metadata = {}
        
        # Handle different conversation states
        if context.conversation_state == ConversationState.GREETING:
            if intent == "greeting":
                response = self._get_random_template("greeting")
                metadata["suggestions"] = [
                    "Check loan eligibility",
                    "Compare lenders",
                    "Calculate EMI",
                    "What can you do?"
                ]
            elif intent == "about_yoursaathi":
                response = self._get_random_template("about_yoursaathi")
                metadata["suggestions"] = ["Check eligibility", "Ask about loans"]
            elif intent == "emi_calculation":
                response = """I'd love to calculate your EMI! 📊

To give you accurate calculations, I need a few quick details:

1️⃣ **Loan Amount** - How much do you want to borrow?
2️⃣ **Loan Type** - Personal, Home, Vehicle, etc.
3️⃣ **Your Credit Score** (optional - for better rate estimates)

Let's start with: **What loan amount are you looking for?** (in ₹)

Example: 500000 or 5 lakhs"""
                context.conversation_state = ConversationState.COLLECTING_PERSONAL_INFO
                context.collected_data["current_field"] = "emi_loan_amount"
                metadata["collecting"] = "loan_amount"
            elif intent == "start_application" or intent == "positive":
                context.conversation_state = ConversationState.COLLECTING_PERSONAL_INFO
                context.collected_data["current_field"] = "name"
                response = self._get_random_template("start_application")
                metadata["collecting"] = "full_name"
            else:
                response = "Hello! I'm Yoursaathi, your AI loan assistant. 🤖\n\nWould you like to:\n1️⃣ Check your loan eligibility\n2️⃣ Ask about loans\n3️⃣ Calculate EMI"
                metadata["suggestions"] = ["Check eligibility", "Tell me about loans", "Calculate EMI"]
        
        elif context.conversation_state == ConversationState.COLLECTING_PERSONAL_INFO:
            response, metadata = self._handle_data_collection(context, message, "personal")
        
        elif context.conversation_state == ConversationState.SHOWING_RESULTS:
            if intent == "why_question":
                response = self._explain_decision(context)
            elif intent == "compare_lenders":
                response = self._compare_lenders(context)
            elif intent == "emi_calculation":
                response = self._calculate_emi_response(context)
            elif intent == "improve_credit":
                credit_score = context.loan_results.get("credit_score", 700) if context.loan_results else 700
                response = self._handle_credit_score_advice(context, credit_score)
            elif intent == "positive":
                response = "Great! What would you like to know more about?\n\n1️⃣ Compare lenders\n2️⃣ Calculate different EMI options\n3️⃣ Understand the decision\n4️⃣ Next steps"
            else:
                response = "I'm here to help! 💙\n\nWould you like me to:\n1️⃣ Explain the decision\n2️⃣ Compare lenders\n3️⃣ Calculate EMI for different tenures\n4️⃣ Give credit improvement tips"
        
        elif intent == "thank_you":
            response = self._get_random_template("thank_you_response")
            metadata["sentiment"] = "positive"
        
        elif intent == "goodbye":
            response = self._get_random_template("goodbye_response")
            context.conversation_state = ConversationState.COMPLETED
            metadata["session_ending"] = True
        elif intent == "escalate":
            context.escalation_requested = True
            ref_id = f"REF{uuid.uuid4().hex[:8].upper()}"
            response = self.response_templates["escalation"][0].format(ref_id=ref_id)
            metadata["escalated"] = True
            metadata["reference_id"] = ref_id
        
        elif intent == "thank_you":
            response = "You're welcome! I'm glad I could help. Is there anything else you'd like to know about your loan options?"
        
        elif intent == "goodbye":
            response = "Thank you for using our service! Remember, you can return anytime to check new offers or ask questions. Have a great day! 👋"
            context.conversation_state = ConversationState.COMPLETED
        
        else:
            response = self._handle_general_query(context, message, intent)
        
        return response, metadata
    
    def _handle_data_collection(
        self,
        context: UserContext,
        message: str,
        category: str
    ) -> Tuple[str, Dict]:
        """Handle progressive data collection through conversation"""
        metadata = {}
        
        # Track what we're collecting
        current_field = context.collected_data.get("current_field", "name")
        
        # EMI Calculator Flow (Quick path without full eligibility)
        if current_field == "emi_loan_amount":
            try:
                # Parse loan amount
                amount_str = message.replace("lakhs", "").replace("lakh", "").replace("₹", "").replace(",", "").strip()
                if "lakh" in message.lower():
                    loan_amount = float(amount_str) * 100000
                else:
                    loan_amount = float(amount_str)
                
                context.collected_data["loan_amount"] = loan_amount
                context.collected_data["current_field"] = "emi_tenure"
                
                response = f"Great! ₹{loan_amount:,.0f}\n\nWhat loan tenure are you considering? (in years)\n\n💡 Common options:\n1️⃣ year\n3️⃣ years\n5️⃣ years\n7️⃣ years\n10 years"
                metadata = {"collecting": "tenure"}
                return response, metadata
            except:
                response = "Please enter a valid amount.\n\nExamples:\n• 500000\n• 5 lakhs\n• 10 lakh"
                metadata = {"error": "invalid_amount"}
                return response, metadata
        
        elif current_field == "emi_tenure":
            try:
                tenure_years = int(message.replace("years", "").replace("year", "").strip())
                if tenure_years < 1 or tenure_years > 30:
                    response = "Tenure should be between 1-30 years. Please try again."
                    metadata = {"error": "invalid_tenure"}
                    return response, metadata
                
                loan_amount = context.collected_data.get("loan_amount", 1000000)
                
                # Calculate EMI for different rates
                response = f"📊 **EMI Calculation for ₹{loan_amount:,.0f} over {tenure_years} years:**\n\n"
                
                # Calculate for different interest rates
                rates = [8.5, 10, 12, 14, 16]
                for rate in rates:
                    monthly_rate = rate / 12 / 100
                    n_months = tenure_years * 12
                    emi = loan_amount * monthly_rate * (1 + monthly_rate)**n_months / ((1 + monthly_rate)**n_months - 1)
                    total_payment = emi * n_months
                    total_interest = total_payment - loan_amount
                    
                    response += f"\n**@ {rate}% p.a.**\n"
                    response += f"• EMI: ₹{emi:,.0f}/month\n"
                    response += f"• Total Interest: ₹{total_interest:,.0f}\n"
                    response += f"• Total Payment: ₹{total_payment:,.0f}\n"
                
                response += f"\n💡 **Pro Tip:** Your actual rate depends on your credit score!\n"
                response += f"• 750+: Get rates around 8-10% ⭐\n"
                response += f"• 700-749: Expect 10-12% ✅\n"
                response += f"• Below 700: May get 14-18% ⚠️\n\n"
                response += f"Want to check your exact eligibility and get personalized rates? Type 'check eligibility'! 🚀"
                
                # Reset to greeting state
                context.conversation_state = ConversationState.GREETING
                context.collected_data.pop("current_field", None)
                
                metadata = {"suggestions": ["Check eligibility", "Calculate for different amount", "Ask about loans"]}
                return response, metadata
            except:
                response = "Please enter a valid number of years (Example: 5)"
                metadata = {"error": "invalid_tenure"}
                return response, metadata
        
        # Full Eligibility Check Flow
        # Step 1: Collect Name
        if current_field == "name":
            context.collected_data["full_name"] = message
            context.collected_data["current_field"] = "dob"
            response = f"Nice to meet you, {message}! 👋\n\nWhat's your date of birth? (DD/MM/YYYY)"
            metadata = {"collecting": "date_of_birth"}
            return response, metadata
        
        # Step 2: Collect Date of Birth
        elif current_field == "dob":
            context.collected_data["date_of_birth"] = message
            context.collected_data["current_field"] = "employment"
            response = "Got it! Now, what's your employment type?\n\n1️⃣ Salaried\n2️⃣ Self-Employed\n3️⃣ Business Owner"
            metadata = {"collecting": "employment_type"}
            return response, metadata
        
        # Step 3: Collect Employment Type
        elif current_field == "employment":
            employment_map = {"1": "Salaried", "2": "Self-Employed", "3": "Business", 
                            "salaried": "Salaried", "self employed": "Self-Employed", 
                            "self-employed": "Self-Employed", "business": "Business"}
            context.collected_data["employment_type"] = employment_map.get(message.lower(), message)
            context.collected_data["current_field"] = "income"
            response = "Perfect! What's your annual income? (in ₹ lakhs)\n\nExample: 5 for ₹5 lakhs, 10 for ₹10 lakhs"
            metadata = {"collecting": "annual_income"}
            return response, metadata
        
        # Step 4: Collect Annual Income
        elif current_field == "income":
            try:
                income_lakhs = float(message.replace("lakhs", "").replace("lakh", "").strip())
                context.collected_data["annual_income"] = income_lakhs * 100000
                context.collected_data["current_field"] = "cibil"
                response = f"Excellent! ₹{income_lakhs} lakhs annually.\n\nDo you know your CIBIL score? (300-900)\n\nIf not, just type 'skip' and I'll estimate it."
                metadata = {"collecting": "cibil_score"}
                return response, metadata
            except:
                response = "Please enter a number (Example: 5 for ₹5 lakhs)"
                metadata = {"error": "invalid_income"}
                return response, metadata
        
        # Step 5: Collect CIBIL Score
        elif current_field == "cibil":
            if message.lower() == "skip":
                context.collected_data["cibil_score"] = 700  # Default estimate
                context.collected_data["current_field"] = "loan_type"
                response = "No problem! I'll work with an estimated score.\n\nWhat type of loan do you need?\n\n1️⃣ Personal Loan\n2️⃣ Home Loan\n3️⃣ Vehicle Loan\n4️⃣ Business Loan\n5️⃣ Education Loan"
                metadata = {"collecting": "loan_type"}
                return response, metadata
            else:
                try:
                    cibil = int(message)
                    if 300 <= cibil <= 900:
                        context.collected_data["cibil_score"] = cibil
                        context.collected_data["current_field"] = "loan_type"
                        
                        # Give feedback on credit score
                        if cibil >= 750:
                            score_msg = "Wow! That's an excellent score! 🌟"
                        elif cibil >= 700:
                            score_msg = "Great score! You're in good shape. 👍"
                        elif cibil >= 650:
                            score_msg = "Decent score, we can work with that. 💪"
                        else:
                            score_msg = "We'll find options for you. 🎯"
                        
                        response = f"{score_msg}\n\nWhat type of loan do you need?\n\n1️⃣ Personal Loan\n2️⃣ Home Loan\n3️⃣ Vehicle Loan\n4️⃣ Business Loan\n5️⃣ Education Loan"
                        metadata = {"collecting": "loan_type"}
                        return response, metadata
                    else:
                        response = "CIBIL score should be between 300-900. Please try again."
                        metadata = {"error": "invalid_cibil"}
                        return response, metadata
                except:
                    response = "Please enter a valid number (300-900) or type 'skip'"
                    metadata = {"error": "invalid_cibil"}
                    return response, metadata
        
        # Step 6: Collect Loan Type
        elif current_field == "loan_type":
            loan_map = {"1": "Personal Loan", "2": "Home Loan", "3": "Vehicle Loan", 
                       "4": "Business Loan", "5": "Education Loan",
                       "personal": "Personal Loan", "home": "Home Loan", 
                       "vehicle": "Vehicle Loan", "car": "Vehicle Loan",
                       "business": "Business Loan", "education": "Education Loan"}
            context.collected_data["loan_type"] = loan_map.get(message.lower(), message)
            context.collected_data["current_field"] = "loan_amount"
            response = f"Got it - {context.collected_data['loan_type']}! 💰\n\nHow much do you need? (in ₹ lakhs)\n\nExample: 10 for ₹10 lakhs"
            metadata = {"collecting": "loan_amount"}
            return response, metadata
        
        # Step 7: Collect Loan Amount
        elif current_field == "loan_amount":
            try:
                amount_lakhs = float(message.replace("lakhs", "").replace("lakh", "").strip())
                context.collected_data["loan_amount"] = amount_lakhs * 100000
                context.collected_data["current_field"] = "existing_emi"
                response = f"Perfect! ₹{amount_lakhs} lakhs.\n\nDo you have any existing loan EMIs per month? (in ₹)\n\nIf none, just type '0'"
                metadata = {"collecting": "existing_emi"}
                return response, metadata
            except:
                response = "Please enter a number (Example: 10 for ₹10 lakhs)"
                metadata = {"error": "invalid_amount"}
                return response, metadata
        
        # Step 8: Collect Existing EMI
        elif current_field == "existing_emi":
            try:
                emi = float(message.replace("₹", "").replace(",", "").strip())
                context.collected_data["existing_emi"] = emi
                context.conversation_state = ConversationState.ANALYZING
                
                response = f"Perfect! I have all the information. 📊\n\nLet me analyze your profile across 15+ lenders...\n\n⏳ This will take just a moment..."
                metadata = {"analyzing": True, "ready_for_prediction": True}
                return response, metadata
            except:
                response = "Please enter a number (Example: 5000 or 0 if none)"
                metadata = {"error": "invalid_emi"}
                return response, metadata
        
        # Fallback
        response = "I didn't catch that. Could you please repeat?"
        return response, metadata
    
    def _explain_decision(self, context: UserContext) -> str:
        """Explain loan decision with reasoning"""
        if not context.loan_results:
            return "I don't have your loan results yet. Would you like to start a new eligibility check?"
        
        # Generate detailed explanation
        explanation = "Let me explain your loan decision:\n\n"
        
        if context.loan_results.get("approved"):
            explanation += "✅ **You're Approved!** Here's why:\n\n"
            explanation += "**Positive Factors:**\n"
            explanation += f"• Your credit score of {context.loan_results.get('credit_score', 'N/A')} is excellent\n"
            explanation += f"• Your income of ₹{context.loan_results.get('income', 0):,.0f} meets requirements\n"
            explanation += f"• Your debt-to-income ratio of {context.loan_results.get('dti', 0):.1f}% is healthy\n\n"
            explanation += "This strong profile makes you eligible for premium rates from top lenders!"
        else:
            explanation += "❌ **Not Approved** - Here's what happened:\n\n"
            explanation += "**Areas Needing Improvement:**\n"
            explanation += f"• Credit score: {context.loan_results.get('credit_score', 'N/A')} (minimum 650 required)\n"
            explanation += f"• Consider improving payment history and reducing credit utilization\n\n"
            explanation += "**Good News:** Most of these can be improved within 3-6 months!"
        
        return explanation
    
    def _compare_lenders(self, context: UserContext) -> str:
        """Compare lenders for user"""
        if not context.loan_results or not context.loan_results.get("lenders"):
            return "I need to analyze your eligibility first before comparing lenders. Shall we start?"
        
        lenders = context.loan_results["lenders"][:3]  # Top 3
        
        comparison = "📊 **Top 3 Lenders for You:**\n\n"
        
        for i, lender in enumerate(lenders, 1):
            comparison += f"**{i}. {lender.get('name', 'Unknown')}**\n"
            comparison += f"   • Interest Rate: {lender.get('rate_min', 0):.2f}%-{lender.get('rate_max', 0):.2f}%\n"
            comparison += f"   • Max Loan: ₹{lender.get('max_amount', 0):,.0f}\n"
            comparison += f"   • Approval Chance: {lender.get('probability', 0):.0f}%\n"
            comparison += f"   • Processing Time: {lender.get('processing_days', 'N/A')} days\n\n"
        
        comparison += "\n**My Recommendation:** I'd suggest {0} because they offer the best combination of interest rate and approval probability for your profile.".format(
            lenders[0].get('name', 'the top option')
        )
        
        return comparison
    
    def _calculate_emi_response(self, context: UserContext) -> str:
        """Generate EMI calculation response"""
        return (
            "I can calculate EMI for different scenarios! Please tell me:\n"
            "1. Loan amount you need (e.g., ₹500000)\n"
            "2. Preferred tenure (e.g., 3 years or 36 months)\n\n"
            "Or just say 'Calculate EMI for 5 lakhs for 3 years' and I'll do it instantly!"
        )
    
    def _handle_general_query(self, context: UserContext, message: str, intent: str) -> str:
        """Handle general queries with enhanced contextual awareness"""
        message_lower = message.lower()
        
        # Loan amount queries
        if any(word in message_lower for word in ["loan amount", "how much", "max loan", "minimum loan", "borrow"]):
            return self._handle_loan_amount_query(context, message_lower)
        
        # Credit score queries with personalized advice
        if any(word in message_lower for word in ["credit score", "cibil", "improve score", "raise score"]):
            credit_score = context.collected_data.get("cibil_score") or (context.loan_results.get("credit_score") if context.loan_results else None)
            if credit_score:
                return self._handle_credit_score_advice(context, credit_score)
            return """Credit score is crucial for loan approval! Here's what you need to know:\n\n**Score Ranges:**\n🌟 750-900: Excellent (Best rates, instant approvals)\n👍 700-749: Good (Approved easily, decent rates)\n😐 650-699: Fair (Selective approvals, higher rates)\n⚠️ 300-649: Needs work (Limited options)\n\n**Quick Improvement Tips:**\n1. Pay all bills on time (35% weightage)\n2. Keep credit card usage under 30% (30% weightage)\n3. Don't apply for multiple loans (10% weightage)\n4. Maintain old credit accounts (15% weightage)\n\nShare your score for personalized advice!"""
        
        # EMI calculation queries
        if any(word in message_lower for word in ["emi", "monthly payment", "installment", "calculate"]):
            if context.loan_results and "estimated_emi" in context.loan_results:
                loan_amount = context.loan_results.get("loan_amount", 1000000)
                interest_rate = context.loan_results.get("estimated_interest_rate", 12)
                examples = self._calculate_emi_examples(loan_amount, interest_rate)
                emi = context.loan_results["estimated_emi"]
                return f"""Your Estimated EMI: ₹{emi:,.0f}/month\n\n**Different Tenure Options:**\n{examples}\n\n**Want Lower EMI? You can:**\n1. Increase tenure (longer term)\n2. Improve credit score (lower interest)\n3. Make larger down payment\n4. Choose lender with better rates"""
            else:
                return """Let me explain EMI with an example:\n\n**₹10 Lakh Personal Loan @ 12%:**\n• 3 years: ₹33,214/month (Total: ₹11.96L)\n• 5 years: ₹22,244/month (Total: ₹13.35L)\n• 7 years: ₹17,251/month (Total: ₹14.49L)\n\n**Key Points:**\n• Longer tenure = Lower EMI, Higher interest\n• Even 1% rate difference saves lakhs!\n\nTell me your loan amount and I'll calculate personalized EMIs!"""
        
        # Interest rate queries
        if "interest rate" in message_lower or "rate of interest" in message_lower:
            credit_score = context.collected_data.get("cibil_score") or (context.loan_results.get("credit_score") if context.loan_results else None)
            if credit_score and credit_score >= 750:
                return """Based on your excellent credit score, you can expect:\n\n💰 **Personal Loan**: 8.5% - 10.5% p.a.\n🏠 **Home Loan**: 6.5% - 8.5% p.a.\n🚗 **Vehicle Loan**: 7.5% - 9.5% p.a.\n\nYou're in the premium tier - negotiate for the best rates!"""
            elif credit_score and credit_score >= 700:
                return """Based on your good credit score, you can expect:\n\n💰 **Personal Loan**: 10.5% - 14% p.a.\n🏠 **Home Loan**: 8.5% - 10% p.a.\n🚗 **Vehicle Loan**: 9.5% - 12% p.a.\n\nYou can improve to premium tier with consistent payments!"""
            return """Interest rates vary by loan type:\n\n💰 **Personal Loan**: 10% - 24% p.a.\n🏠 **Home Loan**: 8.5% - 11% p.a.\n🚗 **Vehicle Loan**: 9% - 15% p.a.\n📚 **Education Loan**: 8% - 13% p.a.\n\nYour rate depends on credit score and profile. Share details for personalized rates!"""
        
        if "document" in message_lower or intent == "document_query":
            return (
                "📄 **Documents Required:**\n\n"
                "**For Salaried:**\n"
                "• PAN Card\n"
                "• Aadhaar Card\n"
                "• Last 3 months' salary slips\n"
                "• Last 6 months' bank statements\n"
                "• Form 16 or ITR (for higher amounts)\n\n"
                "**For Self-Employed:**\n"
                "• PAN Card\n"
                "• Aadhaar Card\n"
                "• Business proof (GST, shop license)\n"
                "• Last 2 years' ITR\n"
                "• Last 6 months' bank statements\n\n"
                "Most lenders also accept digital documents and e-verification!"
            )
        
        if "timeline" in message.lower() or "how long" in message.lower():
            return (
                "⏱️ **Loan Processing Timeline:**\n\n"
                "• **Digital Verification:** 5-10 minutes\n"
                "• **Document Verification:** 1-2 business days\n"
                "• **Credit Assessment:** 2-3 business days\n"
                "• **Approval Decision:** 3-7 business days\n"
                "• **Disbursement:** Within 24-48 hours of approval\n\n"
                "**Fast Track Option:** Some NBFCs like Bajaj Finserv offer instant approval and same-day disbursement for pre-qualified customers!"
            )
        
        if "improve" in message.lower() or "credit score" in message.lower():
            return (
                "💡 **Tips to Improve Your Loan Eligibility:**\n\n"
                "**Immediate Actions (1-3 months):**\n"
                "1. Pay all EMIs on time - most important!\n"
                "2. Reduce credit card utilization below 30%\n"
                "3. Clear any outstanding dues or defaults\n"
                "4. Don't apply to multiple lenders simultaneously\n\n"
                "**Medium-term Actions (3-6 months):**\n"
                "5. Build a longer employment history\n"
                "6. Increase your income (salary hike, side income)\n"
                "7. Close unnecessary credit cards\n"
                "8. Check and dispute credit report errors\n\n"
                "**Advanced Strategies:**\n"
                "9. Add a co-applicant with good credit\n"
                "10. Offer collateral for better terms\n\n"
                "Would you like specific advice for your situation?"
            )
        
        return (
            "I'm not sure I understood that correctly. I can help you with:\n"
            "• Checking loan eligibility\n"
            "• Comparing lenders\n"
            "• Calculating EMI\n"
            "• Understanding loan requirements\n"
            "• Improving your loan chances\n\n"
            "What would you like to know?"
        )
    
    def _get_random_template(self, template_key: str) -> str:
        """Get a random response template"""
        import random
        templates = self.response_templates.get(template_key, ["Hello! How can I help?"])
        return random.choice(templates)
    
    def get_conversation_summary(self, user_id: str) -> Dict:
        """Get summary of user's conversation"""
        if user_id not in self.user_contexts:
            return {}
        
        context = self.user_contexts[user_id]
        return {
            "user_id": user_id,
            "session_id": context.session_id,
            "state": context.conversation_state.value,
            "messages_count": len(context.conversation_history),
            "has_results": context.loan_results is not None,
            "escalated": context.escalation_requested,
            "last_interaction": context.last_interaction.isoformat()
        }
    
    def reset_conversation(self, user_id: str):
        """Reset user conversation"""
        if user_id in self.user_contexts:
            del self.user_contexts[user_id]
            logger.info(f"Reset conversation for user {user_id}")
    
    def _handle_loan_amount_query(self, context: UserContext, message: str) -> str:
        """Provide personalized loan amount guidance"""
        income = context.collected_data.get("annual_income") or (context.loan_results.get("income") if context.loan_results else None)
        
        if income:
            personal_max = income * 3
            home_max = income * 5
            vehicle_max = min(2000000, income * 0.5)
            
            return f"""Based on your annual income of ₹{income:,.0f}, here's what you can typically borrow:

💰 **Personal Loan**: Up to ₹{personal_max:,.0f} (3x annual income)
🏠 **Home Loan**: Up to ₹{home_max:,.0f} (5x annual income)
🚗 **Vehicle Loan**: Up to ₹{vehicle_max:,.0f}
📚 **Education Loan**: Up to ₹30 lakhs (no collateral)
💼 **Business Loan**: Up to ₹{income * 4:,.0f} (4x annual income)

The exact amount depends on your credit score, existing obligations, and lender policies. Would you like to check your specific eligibility?"""
        else:
            return """Loan amounts vary by type and your financial profile:

💰 **Personal Loan**: ₹50,000 - ₹40 lakhs
🏠 **Home Loan**: ₹5 lakhs - ₹10 crores
🚗 **Vehicle Loan**: ₹2 lakhs - ₹50 lakhs
📚 **Education Loan**: ₹1 lakh - ₹1.5 crores
💼 **Business Loan**: ₹1 lakh - ₹50 lakhs

To get your personalized maximum loan amount, share your income details and I'll calculate precisely!"""
    
    def _handle_credit_score_advice(self, context: UserContext, credit_score: int) -> str:
        """Provide personalized credit score improvement advice"""
        if credit_score >= 750:
            return f"""Excellent! Your credit score of {credit_score} is outstanding! 🌟

**Your Advantages:**
✓ Access to premium interest rates (8-10%)
✓ Higher loan amounts approved
✓ Faster approvals (24-48 hours)
✓ Better negotiation power

**To Maintain:**
• Pay all bills on time
• Keep credit utilization under 30%
• Don't apply for too many loans at once

You're in the top tier - lenders will compete for your business!"""
        elif credit_score >= 700:
            return f"""Good! Your credit score of {credit_score} is solid. 👍

**Current Status:**
✓ Eligible for most loans
✓ Moderate interest rates (10-14%)
✓ Standard loan amounts

**To Reach 750+ (6 months):**
1. Pay all EMIs 5 days before due date
2. Reduce credit card usage to 20% of limit
3. Don't close old credit cards
4. Fix any errors in your report

With these steps, you can reach the premium tier!"""
        else:
            return f"""Your credit score of {credit_score} needs improvement. 📈

**Don't Worry - It's Fixable!**

**Immediate Actions (3-6 months):**
1. **Pay Existing Dues:** Clear any overdue payments
2. **On-Time Payments:** Set autopay for all bills
3. **Credit Utilization:** Keep below 30% on cards
4. **Check Report:** Get free report from CIBIL - fix errors
5. **Don't Apply:** Avoid new credit for 6 months

**Alternative Options Now:**
• Secured loans (against FD, property)
• Smaller loans from NBFCs
• Co-applicant with good credit

Expected improvement: 50-100 points in 6 months with discipline!"""
    
    def _calculate_emi_examples(self, loan_amount: float, interest_rate: float) -> str:
        """Calculate and show EMI for different tenures"""
        tenures = [3, 5, 7]
        examples = []
        
        for years in tenures:
            months = years * 12
            r = interest_rate / 1200
            emi = loan_amount * r * (1 + r)**months / ((1 + r)**months - 1)
            total = emi * months
            examples.append(f"• {years} years @ {interest_rate}%: ₹{emi:,.0f}/month (Total: ₹{total/100000:.2f}L)")
        
        return "\n".join(examples)


# Global instance
yoursaathi_assistant = YoursaathiAssistant()
