# 💰 Cashbook Analyzer Pro


A comprehensive web application for automated financial analysis and cashbook management. Transform raw financial data into actionable insights with interactive dashboards and stunning visualizations.

## ✨ Features

- 📊 **Interactive Dashboard** - Real-time financial metrics and KPI tracking
- 🏢 **Account Head Analysis** - Detailed breakdown by main account categories
- 📦 **Category-wise Analytics** - Drill-down into sub-categories with pie charts
- 💰 **Expense Type Analysis** - Treemap visualizations for expense patterns
- 🔍 **Smart Filtering** - Advanced search and filtering capabilities
- 📤 **Export Functionality** - Generate detailed reports in CSV format
- 📈 **Interactive Charts** - Plotly-powered visualizations with hover effects
- ✅ **Data Quality Checks** - Automated validation and integrity verification

## 🛠️ Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/cashbook-analyzer-pro.git
   cd cashbook-analyzer-pro

2. **Install dependencies
   pip install -r requirements.txt

3. Prepare your data
Place your Excel file in directory
Ensure the file follows the required format (see Data Format below)

4. Run the application
   streamlit run main.py

5. 📁 Data Format
Your Excel file should contain these columns:

Column	        Description	             Format
Date	          Transaction              date	DD-MM-YYYY
Descriptions	  Transaction              description	Text
Accounts_head	  Main account             category	Text
Category	      Sub-category	           Text
Expense_types  	Detailed expense type	   Text
Type	          Transaction type	       Expense/Laibility
Laibility	      Income amounts	         Number
Expense	        Expense amounts	         Number


🚀 Usage
Dashboard Overview: View real-time financial metrics and key performance indicators
Cashbook Management: Browse all transactions with search and filter capabilities
Account Head Analysis: Analyze performance by main account categories
Expense Summary: Comprehensive analysis of categories and expense types
Export Reports: Generate and download detailed financial reports

