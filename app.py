import streamlit as st
import pandas as pd
from io import BytesIO
import plotly.express as px
from datetime import datetime as dt
import re

# Page configuration
st.set_page_config(
    page_title="Cashbook Analysis",
    page_icon="📊",
    layout="wide"
)

# ✅ Load data function with proper cleaning
@st.cache_data
def load_cashbook():
    try:
        df = pd.read_excel("data/august_cashbook.xlsx")
        
        # Clean column names (remove extra spaces)
        df.columns = df.columns.str.strip()
        
        # Convert date column to datetime
        if 'Date' in df.columns:
            df['Date'] = pd.to_datetime(df['Date'], dayfirst=True, errors='coerce')
        
        # Clean numeric columns - remove commas and convert to float
        numeric_columns = ['Laibility', 'Expense']
        for col in numeric_columns:
            if col in df.columns:
                # Convert to string first, then clean, then convert to float
                df[col] = df[col].astype(str)
                df[col] = df[col].str.replace(',', '').str.replace(' ', '')
                df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0)
        
        return df
    except Exception as e:
        st.error(f"Error loading data: {str(e)}")
        return pd.DataFrame()

df = load_cashbook()

# Sidebar navigation
page = st.sidebar.radio(
    "✨ Menu",
    ( 
        "📈 Dashboard",
        "💵 Cashbook",
        "💵 Expense Summary",
        "📚 User Guide",
    )
)

if page == "📈 Dashboard":
    st.title("📈 Cashbook Dashboard")
    
    if df.empty:
        st.warning("No data loaded. Please check your Excel file.")
    else:
        # ✅ CORRECTED CALCULATIONS based on your actual data
        opening_balance_row = df[df['Expense_types'].str.contains('opennin', case=False, na=False)]
        if not opening_balance_row.empty:
            opening_balance = opening_balance_row['Laibility'].iloc[0]
        else:
            opening_balance = 0
        
        total_liability = df[df['Type'] == 'Laibility']['Laibility'].sum()
        total_expense = df[df['Type'] == 'Expense']['Expense'].sum()
        net_balance = opening_balance + total_liability - total_expense

        # Main Metrics
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Opening Balance", f"৳{opening_balance:,.2f}")
        col2.metric("Total Liability", f"৳{total_liability:,.2f}")
        col3.metric("Total Expense", f"৳{total_expense:,.2f}")
        col4.metric("Net Balance", f"৳{net_balance:,.2f}")

        # Quick Stats Row
        st.subheader("📊 Quick Statistics")
        stats_col1, stats_col2, stats_col3, stats_col4 = st.columns(4)
        
        with stats_col1:
            total_transactions = len(df)
            st.metric("Total Transactions", total_transactions)
        
        with stats_col2:
            liability_count = len(df[df['Type'] == 'Laibility'])
            st.metric("Liability Transactions", liability_count)
        
        with stats_col3:
            expense_count = len(df[df['Type'] == 'Expense'])
            st.metric("Expense Transactions", expense_count)
        
        with stats_col4:
            days_covered = (df['Date'].max() - df['Date'].min()).days + 1
            st.metric("Days Covered", days_covered)

        # Account Head Analysis
        st.subheader("🏢 Account Head Analysis")
        acc_col1, acc_col2 = st.columns(2)
        
        with acc_col1:
            # Account Head - Liability
            liability_by_account = df[df['Type'] == 'Laibility'].groupby('Accounts_head')['Laibility'].sum().reset_index()
            if not liability_by_account.empty:
                fig = px.bar(
                    liability_by_account.sort_values('Laibility', ascending=False).head(8),
                    x='Accounts_head',
                    y='Laibility',
                    title='Top 8 Liability Account Heads',
                    color='Laibility',
                    color_continuous_scale='Viridis',
                    text='Laibility'
                )
                fig.update_traces(texttemplate='৳%{text:,.0f}', textposition='outside')
                fig.update_layout(xaxis_tickangle=-45, height=400, showlegend=False)
                st.plotly_chart(fig, use_container_width=True)
        
        with acc_col2:
            # Account Head - Expense
            expense_by_account = df[df['Type'] == 'Expense'].groupby('Accounts_head')['Expense'].sum().reset_index()
            if not expense_by_account.empty:
                fig = px.bar(
                    expense_by_account.sort_values('Expense', ascending=False).head(8),
                    x='Accounts_head',
                    y='Expense',
                    title='Top 8 Expense Account Heads',
                    color='Expense',
                    color_continuous_scale='Reds',
                    text='Expense'
                )
                fig.update_traces(texttemplate='৳%{text:,.0f}', textposition='outside')
                fig.update_layout(xaxis_tickangle=-45, height=400, showlegend=False)
                st.plotly_chart(fig, use_container_width=True)

        # Category Analysis
        st.subheader("📦 Category Analysis")
        cat_col1, cat_col2 = st.columns(2)
        
        with cat_col1:
            # Category - Liability Pie Chart
            liability_by_category = df[df['Type'] == 'Laibility'].groupby('Category')['Laibility'].sum().reset_index()
            if not liability_by_category.empty:
                fig = px.pie(
                    liability_by_category,
                    values='Laibility',
                    names='Category',
                    title='Liability Distribution by Category',
                    hole=0.3,
                    color_discrete_sequence=px.colors.sequential.Viridis
                )
                fig.update_traces(textinfo='percent+label+value', texttemplate='%{label}<br>৳%{value:,.0f}<br>(%{percent})')
                st.plotly_chart(fig, use_container_width=True)
        
        with cat_col2:
            # Category - Expense Pie Chart
            expense_by_category = df[df['Type'] == 'Expense'].groupby('Category')['Expense'].sum().reset_index()
            if not expense_by_category.empty:
                fig = px.pie(
                    expense_by_category,
                    values='Expense',
                    names='Category',
                    title='Expense Distribution by Category',
                    hole=0.3,
                    color_discrete_sequence=px.colors.sequential.Reds
                )
                fig.update_traces(textinfo='percent+label+value', texttemplate='%{label}<br>৳%{value:,.0f}<br>(%{percent})')
                st.plotly_chart(fig, use_container_width=True)

        # Expense Types Analysis
        st.subheader("💰 Expense Types Analysis")
        exp_col1, exp_col2 = st.columns(2)
        
        with exp_col1:
            # Expense Types Bar Chart - Top 10
            expense_types = df[df['Type'] == 'Expense'].groupby('Expense_types')['Expense'].sum().reset_index()
            if not expense_types.empty:
                fig = px.bar(
                    expense_types.sort_values('Expense', ascending=False).head(10),
                    x='Expense_types',
                    y='Expense',
                    title='Top 10 Expense Types',
                    color='Expense',
                    color_continuous_scale='Oranges',
                    text='Expense'
                )
                fig.update_traces(texttemplate='৳%{text:,.0f}', textposition='outside')
                fig.update_layout(xaxis_tickangle=-45, height=400, showlegend=False)
                st.plotly_chart(fig, use_container_width=True)
        
        with exp_col2:
            # Expense Types Treemap
            if not expense_types.empty:
                fig = px.treemap(
                    expense_types,
                    path=['Expense_types'],
                    values='Expense',
                    title='Expense Types Hierarchy',
                    color='Expense',
                    color_continuous_scale='Reds'
                )
                fig.update_layout(height=400)
                st.plotly_chart(fig, use_container_width=True)

        # Daily Trend Analysis
        st.subheader("📅 Daily Cash Flow Trend")
        daily_data = df.groupby('Date').agg({
            'Laibility': 'sum',
            'Expense': 'sum'
        }).reset_index()
        daily_data['Net'] = daily_data['Laibility'] - daily_data['Expense']
        
        fig = px.line(
            daily_data,
            x='Date',
            y=['Laibility', 'Expense', 'Net'],
            title='Daily Cash Flow Movement',
            labels={'value': 'Amount (৳)', 'variable': 'Transaction Type'},
            color_discrete_map={
                'Laibility': '#00CC96',
                'Expense': '#EF553B',
                'Net': '#636EFA'
            }
        )
        fig.update_layout(height=400, legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1))
        st.plotly_chart(fig, use_container_width=True)

        # Top Transactions Section
        st.subheader("🔝 Top Transactions")
        
        top_col1, top_col2 = st.columns(2)
        
        with top_col1:
            st.info("🏆 Top 5 Liabilities")
            top_liabilities = df[df['Type'] == 'Laibility'].nlargest(5, 'Laibility')[
                ['Date', 'Descriptions', 'Accounts_head', 'Laibility']
            ]
            top_liabilities['Date'] = top_liabilities['Date'].dt.strftime('%Y-%m-%d')
            st.dataframe(
                top_liabilities.style.format({'Laibility': '৳{:,.2f}'}),
                height=250,
                use_container_width=True
            )
        
        with top_col2:
            st.info("🏆 Top 5 Expenses")
            top_expenses = df[df['Type'] == 'Expense'].nlargest(5, 'Expense')[
                ['Date', 'Descriptions', 'Accounts_head', 'Expense']
            ]
            top_expenses['Date'] = top_expenses['Date'].dt.strftime('%Y-%m-%d')
            st.dataframe(
                top_expenses.style.format({'Expense': '৳{:,.2f}'}),
                height=250,
                use_container_width=True
            )

        # Summary Statistics
        st.subheader("📋 Summary Statistics")
        
        sum_col1, sum_col2, sum_col3 = st.columns(3)
        
        with sum_col1:
            st.write("**Account Head Summary**")
            account_summary = df.groupby('Accounts_head').agg({
                'Laibility': 'sum',
                'Expense': 'sum'
            }).round(2)
            st.dataframe(account_summary.style.format('৳{:,.2f}'), height=300)
        
        with sum_col2:
            st.write("**Category Summary**")
            category_summary = df.groupby('Category').agg({
                'Laibility': 'sum',
                'Expense': 'sum'
            }).round(2)
            st.dataframe(category_summary.style.format('৳{:,.2f}'), height=300)
        
        with sum_col3:
            st.write("**Expense Types Summary**")
            expense_type_summary = df.groupby('Expense_types').agg({
                'Expense': 'sum'
            }).round(2).nlargest(8, 'Expense')
            st.dataframe(expense_type_summary.style.format('৳{:,.2f}'), height=300)

        # Additional Insights
        st.subheader("💡 Additional Insights")
        
        insight_col1, insight_col2, insight_col3, insight_col4 = st.columns(4)
        
        with insight_col1:
            avg_liability = df[df['Type'] == 'Laibility']['Laibility'].mean()
            st.metric("Avg Liability per Transaction", f"৳{avg_liability:,.2f}")
        
        with insight_col2:
            avg_expense = df[df['Type'] == 'Expense']['Expense'].mean()
            st.metric("Avg Expense per Transaction", f"৳{avg_expense:,.2f}")
        
        with insight_col3:
            max_expense = df['Expense'].max()
            st.metric("Highest Single Expense", f"৳{max_expense:,.2f}")
        
        with insight_col4:
            max_liability = df['Laibility'].max()
            st.metric("Highest Single Liability", f"৳{max_liability:,.2f}")

elif page == "💵 Cashbook":
    st.title("💵 Cashbook Entries")
    
    # Quick summary stats
    total_entries = len(df)
    liability_entries = len(df[df['Type'] == 'Laibility'])
    expense_entries = len(df[df['Type'] == 'Expense'])
    
    col1, col2, col3 = st.columns(3)
    col1.metric("Total Entries", total_entries)
    col2.metric("Liability Entries", liability_entries)
    col3.metric("Expense Entries", expense_entries)
    
    # Search and filter functionality
    st.subheader("🔍 Search & Filter")
    search_col1, search_col2, search_col3 = st.columns(3)
    
    with search_col1:
        search_text = st.text_input("Search Descriptions", "")
    
    with search_col2:
        account_filter = st.multiselect(
            "Filter by Account Head",
            options=sorted(df['Accounts_head'].unique()),
            default=[]
        )
    
    with search_col3:
        type_filter = st.multiselect(
            "Filter by Type",
            options=sorted(df['Type'].unique()),
            default=[]
        )
    
    # Apply filters
    filtered_df = df.copy()
    
    if search_text:
        filtered_df = filtered_df[filtered_df['Descriptions'].str.contains(search_text, case=False, na=False)]
    
    if account_filter:
        filtered_df = filtered_df[filtered_df['Accounts_head'].isin(account_filter)]
    
    if type_filter:
        filtered_df = filtered_df[filtered_df['Type'].isin(type_filter)]
    
    # Show filtered results count
    st.info(f"Showing {len(filtered_df)} of {total_entries} entries")
    
    # Format the dataframe for better display
    display_df = filtered_df.copy()
    display_df['Date'] = display_df['Date'].dt.strftime('%Y-%m-%d')
    
    # Format currency columns
    display_df['Laibility'] = display_df['Laibility'].apply(lambda x: f"৳{x:,.2f}" if x > 0 else "")
    display_df['Expense'] = display_df['Expense'].apply(lambda x: f"৳{x:,.2f}" if x > 0 else "")
    
    # Reorder columns for better readability
    column_order = ['Date', 'Descriptions', 'Accounts_head', 'Category', 'Expense_types', 'Type', 'Laibility', 'Expense']
    display_df = display_df[column_order]
    
    # Display the dataframe with better styling
    st.dataframe(
        display_df,
        use_container_width=True,
        height=600,
        hide_index=True
    )
    
    # Summary of filtered results
    st.subheader("📊 Filtered Summary")
    
    summary_col1, summary_col2, summary_col3 = st.columns(3)
    
    with summary_col1:
        total_liability = filtered_df[filtered_df['Type'] == 'Laibility']['Laibility'].sum()
        st.metric("Total Liability", f"৳{total_liability:,.2f}")
    
    with summary_col2:
        total_expense = filtered_df[filtered_df['Type'] == 'Expense']['Expense'].sum()
        st.metric("Total Expense", f"৳{total_expense:,.2f}")
    
    with summary_col3:
        net_balance = total_liability - total_expense
        st.metric("Net Balance", f"৳{net_balance:,.2f}")
    
    # Export functionality
    st.subheader("💾 Export Options")
    
    export_col1, export_col2 = st.columns(2)
    
    with export_col1:
        if st.button("📥 Export Filtered Data to Excel"):
            csv = filtered_df.to_csv(index=False)
            st.download_button(
                label="Download CSV",
                data=csv,
                file_name="filtered_cashbook.csv",
                mime="text/csv"
            )
    
    with export_col2:
        if st.button("📊 Export Summary Report"):
            # Create summary report
            summary_data = {
                'Metric': ['Total Entries', 'Liability Entries', 'Expense Entries', 
                          'Total Liability', 'Total Expense', 'Net Balance'],
                'Value': [len(filtered_df), 
                         len(filtered_df[filtered_df['Type'] == 'Laibility']),
                         len(filtered_df[filtered_df['Type'] == 'Expense']),
                         total_liability, total_expense, net_balance]
            }
            summary_df = pd.DataFrame(summary_data)
            csv = summary_df.to_csv(index=False)
            st.download_button(
                label="Download Summary",
                data=csv,
                file_name="cashbook_summary.csv",
                mime="text/csv"
            )
    
    # Quick analysis charts
    st.subheader("📈 Quick Analysis")
    
    analysis_col1, analysis_col2 = st.columns(2)
    
    with analysis_col1:
        # Daily transaction count
        daily_count = filtered_df.groupby('Date').size().reset_index(name='Count')
        if not daily_count.empty:
            fig = px.bar(
                daily_count,
                x='Date',
                y='Count',
                title='Daily Transaction Count',
                color='Count',
                color_continuous_scale='Blues'
            )
            st.plotly_chart(fig, use_container_width=True)
    
    with analysis_col2:
        # Type distribution
        type_distribution = filtered_df['Type'].value_counts().reset_index()
        if not type_distribution.empty:
            fig = px.pie(
                type_distribution,
                values='count',
                names='Type',
                title='Transaction Type Distribution',
                color_discrete_sequence=px.colors.qualitative.Set3
            )
            st.plotly_chart(fig, use_container_width=True)
    
    # Data quality check
    st.subheader("✅ Data Quality Check")
    
    quality_col1, quality_col2, quality_col3 = st.columns(3)
    
    with quality_col1:
        missing_dates = filtered_df['Date'].isnull().sum()
        st.metric("Missing Dates", missing_dates, delta_color="inverse")
    
    with quality_col2:
        missing_descriptions = filtered_df['Descriptions'].isnull().sum()
        st.metric("Missing Descriptions", missing_descriptions, delta_color="inverse")
    
    with quality_col3:
        zero_amounts = len(filtered_df[(filtered_df['Laibility'] == 0) & (filtered_df['Expense'] == 0)])
        st.metric("Zero Amount Entries", zero_amounts, delta_color="inverse")
    
    # Show sample of recent transactions
    st.subheader("🆕 Recent Transactions")
    recent_transactions = filtered_df.sort_values('Date', ascending=False).head(5)
    recent_transactions['Date'] = recent_transactions['Date'].dt.strftime('%Y-%m-%d')
    
    for _, row in recent_transactions.iterrows():
        amount = row['Laibility'] if row['Type'] == 'Laibility' else row['Expense']
        amount_display = f"৳{amount:,.2f}"
        
        if row['Type'] == 'Laibility':
            st.success(f"**{row['Date']}**: {row['Descriptions']} - {amount_display} 💰")
        else:
            st.error(f"**{row['Date']}**: {row['Descriptions']} - {amount_display} 💸")
            # Use red color for expense entries

        
elif page == "💵 Expense Summary":
    st.title("📊 Comprehensive Financial Analysis")
    
    # Quick Summary Metrics
    st.subheader("📈 Quick Summary")
    col1, col2, col3, col4 = st.columns(4)
    
    total_liability = df['Laibility'].sum()
    total_expense = df['Expense'].sum()
    unique_accounts = df['Accounts_head'].nunique()
    unique_categories = df['Category'].nunique()
    
    col1.metric("Total Liability", f"৳{total_liability:,.2f}")
    col2.metric("Total Expense", f"৳{total_expense:,.2f}")
    col3.metric("Account Heads", unique_accounts)
    col4.metric("Categories", unique_categories)

    # Account Head Analysis
    st.subheader("🏢 Account Head Analysis")
    
    # Account Head Summary
    accounts_summary = df.groupby('Accounts_head').agg({
        'Laibility': 'sum',
        'Expense': 'sum',
        'Date': 'count'
    }).rename(columns={'Date': 'Transactions'}).reset_index()
    
    acc_col1, acc_col2 = st.columns(2)
    
    with acc_col1:
        st.write("**Top Account Heads by Liability**")
        top_liability_accounts = accounts_summary.nlargest(10, 'Laibility')[['Accounts_head', 'Laibility', 'Transactions']]
        st.dataframe(
            top_liability_accounts.style.format({'Laibility': '৳{:,.2f}'}),
            height=400,
            use_container_width=True
        )
    
    with acc_col2:
        st.write("**Top Account Heads by Expense**")
        top_expense_accounts = accounts_summary.nlargest(10, 'Expense')[['Accounts_head', 'Expense', 'Transactions']]
        st.dataframe(
            top_expense_accounts.style.format({'Expense': '৳{:,.2f}'}),
            height=400,
            use_container_width=True
        )
    
    # Account Head Charts
    st.subheader("📊 Account Head Visualizations")
    
    acc_chart_col1, acc_chart_col2 = st.columns(2)
    
    with acc_chart_col1:
        # Liability by Account Head
        liability_accounts = accounts_summary.nlargest(8, 'Laibility')
        if not liability_accounts.empty:
            fig = px.bar(
                liability_accounts,
                x='Accounts_head',
                y='Laibility',
                title='Top 8 Liability Account Heads',
                color='Laibility',
                color_continuous_scale='Viridis',
                text='Laibility'
            )
            fig.update_traces(texttemplate='৳%{text:,.0f}', textposition='outside')
            fig.update_layout(xaxis_tickangle=-45, height=400, showlegend=False)
            st.plotly_chart(fig, use_container_width=True)
    
    with acc_chart_col2:
        # Expense by Account Head
        expense_accounts = accounts_summary.nlargest(8, 'Expense')
        if not expense_accounts.empty:
            fig = px.bar(
                expense_accounts,
                x='Accounts_head',
                y='Expense',
                title='Top 8 Expense Account Heads',
                color='Expense',
                color_continuous_scale='Reds',
                text='Expense'
            )
            fig.update_traces(texttemplate='৳%{text:,.0f}', textposition='outside')
            fig.update_layout(xaxis_tickangle=-45, height=400, showlegend=False)
            st.plotly_chart(fig, use_container_width=True)

    # Category Analysis
    st.subheader("📦 Category Analysis")
    
    # Category Summary
    category_summary = df.groupby('Category').agg({
        'Laibility': 'sum',
        'Expense': 'sum',
        'Date': 'count'
    }).rename(columns={'Date': 'Transactions'}).reset_index()
    
    cat_col1, cat_col2 = st.columns(2)
    
    with cat_col1:
        st.write("**Categories by Liability**")
        liability_categories = category_summary.nlargest(10, 'Laibility')[['Category', 'Laibility', 'Transactions']]
        st.dataframe(
            liability_categories.style.format({'Laibility': '৳{:,.2f}'}),
            height=400,
            use_container_width=True
        )
    
    with cat_col2:
        st.write("**Categories by Expense**")
        expense_categories = category_summary.nlargest(10, 'Expense')[['Category', 'Expense', 'Transactions']]
        st.dataframe(
            expense_categories.style.format({'Expense': '৳{:,.2f}'}),
            height=400,
            use_container_width=True
        )
    
    # Category Charts
    st.subheader("📈 Category Visualizations")
    
    cat_chart_col1, cat_chart_col2 = st.columns(2)
    
    with cat_chart_col1:
        # Liability by Category Pie Chart
        liability_categories = category_summary.nlargest(8, 'Laibility')
        if not liability_categories.empty:
            fig = px.pie(
                liability_categories,
                values='Laibility',
                names='Category',
                title='Liability Distribution by Category',
                hole=0.3,
                color_discrete_sequence=px.colors.sequential.Viridis
            )
            fig.update_traces(textinfo='percent+label+value', texttemplate='%{label}<br>৳%{value:,.0f}')
            st.plotly_chart(fig, use_container_width=True)
    
    with cat_chart_col2:
        # Expense by Category Pie Chart
        expense_categories = category_summary.nlargest(8, 'Expense')
        if not expense_categories.empty:
            fig = px.pie(
                expense_categories,
                values='Expense',
                names='Category',
                title='Expense Distribution by Category',
                hole=0.3,
                color_discrete_sequence=px.colors.sequential.Reds
            )
            fig.update_traces(textinfo='percent+label+value', texttemplate='%{label}<br>৳%{value:,.0f}')
            st.plotly_chart(fig, use_container_width=True)

    # Expense Types Analysis
    st.subheader("💰 Expense Types Analysis")
    
    # Expense Types Summary
    expense_types_summary = df.groupby('Expense_types').agg({
        'Expense': 'sum',
        'Date': 'count'
    }).rename(columns={'Date': 'Transactions'}).reset_index()
    
    exp_col1, exp_col2 = st.columns(2)
    
    with exp_col1:
        st.write("**Top Expense Types**")
        top_expense_types = expense_types_summary.nlargest(10, 'Expense')[['Expense_types', 'Expense', 'Transactions']]
        st.dataframe(
            top_expense_types.style.format({'Expense': '৳{:,.2f}'}),
            height=400,
            use_container_width=True
        )
    
    with exp_col2:
        st.write("**Expense Types Transaction Count**")
        transaction_count = expense_types_summary.nlargest(10, 'Transactions')[['Expense_types', 'Transactions', 'Expense']]
        st.dataframe(
            transaction_count.style.format({'Expense': '৳{:,.2f}'}),
            height=400,
            use_container_width=True
        )
    
    # Expense Types Charts
    st.subheader("📊 Expense Types Visualizations")
    
    exp_chart_col1, exp_chart_col2 = st.columns(2)
    
    with exp_chart_col1:
        # Expense Types Bar Chart
        top_expenses = expense_types_summary.nlargest(10, 'Expense')
        if not top_expenses.empty:
            fig = px.bar(
                top_expenses,
                x='Expense_types',
                y='Expense',
                title='Top 10 Expense Types',
                color='Expense',
                color_continuous_scale='Oranges',
                text='Expense'
            )
            fig.update_traces(texttemplate='৳%{text:,.0f}', textposition='outside')
            fig.update_layout(xaxis_tickangle=-45, height=400, showlegend=False)
            st.plotly_chart(fig, use_container_width=True)
    
    with exp_chart_col2:
        # Expense Types Treemap
        if not expense_types_summary.empty:
            fig = px.treemap(
                expense_types_summary.nlargest(15, 'Expense'),
                path=['Expense_types'],
                values='Expense',
                title='Expense Types Hierarchy',
                color='Expense',
                color_continuous_scale='Reds'
            )
            fig.update_layout(height=400)
            st.plotly_chart(fig, use_container_width=True)

    # Additional Insights
    st.subheader("💡 Additional Insights")
    
    insight_col1, insight_col2, insight_col3, insight_col4 = st.columns(4)
    
    with insight_col1:
        avg_expense_per_type = expense_types_summary['Expense'].mean()
        st.metric("Avg Expense per Type", f"৳{avg_expense_per_type:,.2f}")
    
    with insight_col2:
        most_common_expense = expense_types_summary.nlargest(1, 'Transactions')['Expense_types'].iloc[0]
        st.metric("Most Common Expense Type", most_common_expense)
    
    with insight_col3:
        highest_expense_type = expense_types_summary.nlargest(1, 'Expense')['Expense_types'].iloc[0]
        st.metric("Highest Expense Type", highest_expense_type)
    
    with insight_col4:
        total_expense_types = len(expense_types_summary)
        st.metric("Total Expense Types", total_expense_types)

    # Export Options
    st.subheader("💾 Export Reports")
    
    export_col1, export_col2, export_col3 = st.columns(3)
    
    with export_col1:
        if st.button("📥 Export Account Head Summary"):
            csv = accounts_summary.to_csv(index=False)
            st.download_button(
                label="Download CSV",
                data=csv,
                file_name="account_head_summary.csv",
                mime="text/csv"
            )
    
    with export_col2:
        if st.button("📥 Export Category Summary"):
            csv = category_summary.to_csv(index=False)
            st.download_button(
                label="Download CSV",
                data=csv,
                file_name="category_summary.csv",
                mime="text/csv"
            )
    
    with export_col3:
        if st.button("📥 Export Expense Types Summary"):
            csv = expense_types_summary.to_csv(index=False)
            st.download_button(
                label="Download CSV",
                data=csv,
                file_name="expense_types_summary.csv",
                mime="text/csv"
            )
    





























elif page == "📚 User Guide":
    st.title("📚 About Cashbook Analyzer Pro")
    
    # App Introduction
    st.header("🌟 Welcome to Cashbook Analyzer Pro!")
    st.write("""
    Cashbook Analyzer Pro is a comprehensive financial analysis application designed to help you 
    gain deep insights into your cashbook data. This powerful tool transforms your raw financial 
    data into meaningful visualizations and actionable insights.
    """)
    
    # Features Overview
    st.header("✨ Key Features")
    
    features_col1, features_col2, features_col3 = st.columns(3)
    
    with features_col1:
        st.subheader("📊 Dashboard Overview")
        st.write("""
        - Real-time financial metrics
        - Interactive charts and graphs
        - Quick summary statistics
        - Top transactions analysis
        """)
    
    with features_col2:
        st.subheader("💵 Cashbook Management")
        st.write("""
        - Complete transaction viewing
        - Advanced search and filtering
        - Data export capabilities
        - Data quality checks
        """)
    
    with features_col3:
        st.subheader("📈 Advanced Analysis")
        st.write("""
        - Account head analysis
        - Category-wise breakdown
        - Expense type tracking
        - Time series analysis
        """)
    
    # Technology Stack
    st.header("🛠️ Technology Stack")
    
    tech_col1, tech_col2, tech_col3, tech_col4 = st.columns(4)
    
    with tech_col1:
        st.info("**Python**\n\nCore programming language")
    
    with tech_col2:
        st.info("**Pandas**\n\nData manipulation & analysis")
    
    with tech_col3:
        st.info("**Streamlit**\n\nWeb interface framework")
    
    with tech_col4:
        st.info("**Plotly**\n\nInteractive visualizations")
    
    # Data Structure Guide
    st.header("📋 Data Structure Guide")
    
    st.write("""
    Your Excel file should contain the following columns for optimal analysis:
    """)
    
    data_guide_col1, data_guide_col2 = st.columns(2)
    
    with data_guide_col1:
        st.subheader("Required Columns")
        st.markdown("""
        - **Date**: Transaction date (DD-MM-YYYY format)
        - **Descriptions**: Brief description of the transaction
        - **Accounts_head**: Main account category
        - **Category**: Sub-category for detailed classification
        - **Expense_types**: Specific type of expense/income
        - **Type**: Transaction type (Expense/Laibility)
        - **Laibility**: Income/liability amounts
        - **Expense**: Expense amounts
        """)
    
    with data_guide_col2:
        st.subheader("Data Format Tips")
        st.markdown("""
        - ✅ Use consistent date format
        - ✅ Maintain uniform naming in categories
        - ✅ Ensure numeric values without text in amount columns
        - ✅ Keep column headers exactly as specified
        - ✅ Include opening balance with 'opennin' in Expense_types
        """)
    
    # User Guide
    st.header("📖 User Guide")
    
    with st.expander("🚀 Getting Started", expanded=True):
        st.markdown("""
        1. **Prepare Your Data**: Ensure your Excel file follows the required format
        2. **Upload/Load Data**: The app automatically loads from 'data/august_cashbook.xlsx'
        3. **Navigate**: Use the sidebar menu to explore different sections
        4. **Analyze**: Interact with charts and tables for insights
        5. **Export**: Download reports and filtered data as needed
        """)
    
    with st.expander("📊 Understanding the Dashboard"):
        st.markdown("""
        - **Opening Balance**: Initial cash position
        - **Total Liability**: Sum of all income/liability transactions
        - **Total Expense**: Sum of all expense transactions
        - **Net Balance**: Current cash position (Opening + Liability - Expense)
        - **Charts**: Interactive visualizations for deeper analysis
        """)
    
    with st.expander("🔍 Using Analysis Pages"):
        st.markdown("""
        - **Account Head Analysis**: View performance by main account categories
        - **Category Analysis**: Drill down into sub-categories
        - **Expense Types**: Analyze specific expense categories
        - **Time Series**: Track financial trends over time
        """)
    
    # Sample Data Structure Table
    st.header("📝 Sample Data Structure")
    
    sample_data = pd.DataFrame({
        'Column Name': ['Date', 'Descriptions', 'Accounts_head', 'Category', 
                       'Expense_types', 'Type', 'Laibility', 'Expense'],
        'Data Type': ['Date', 'Text', 'Text', 'Text', 'Text', 'Text', 'Number', 'Number'],
        'Example': ['01-08-2025', 'Office Supplies Purchase', 'Operating Expenses', 
                   'Administrative Expenses', 'Office Supplies', 'Expense', '0', '500.00'],
        'Required': ['✅', '✅', '✅', '✅', '✅', '✅', '✅', '✅']
    })
    
    st.dataframe(sample_data, hide_index=True, use_container_width=True)
    
    # Best Practices
    st.header("💡 Best Practices")
    
    best_col1, best_col2 = st.columns(2)
    
    with best_col1:
        st.subheader("Data Maintenance")
        st.markdown("""
        - Regularly update your cashbook data
        - Maintain consistent naming conventions
        - Review data quality regularly
        - Backup your data files
        """)
    
    with best_col2:
        st.subheader("Analysis Tips")
        st.markdown("""
        - Compare monthly trends
        - Identify top expense categories
        - Monitor account head performance
        - Track expense type patterns
        """)
    
    # Support & Contact
    st.header("📞 Support & Feedback")
    
    support_col1, support_col2 = st.columns(2)
    
    with support_col1:
        st.subheader("Need Help?")
        st.write("""
        If you encounter any issues or have questions:
        - Check the data format requirements
        - Ensure all required columns are present
        - Verify numeric values are properly formatted
        """)
    
    with support_col2:
        st.subheader("Provide Feedback")
        st.write("""
        We welcome your feedback to improve the application:
        - Feature suggestions
        - Bug reports
        - User experience comments
        """)
    
    # Version Information
    st.header("ℹ️ Version Information")
    
    version_col1, version_col2, version_col3 = st.columns(3)
    
    with version_col1:
        st.metric("App Version", "1.0.0")
    
    with version_col2:
        st.metric("Last Updated", "2025")
    
    with version_col3:
        st.metric("Python Version", "3.8+")
    
    # Footer
    st.markdown("---")
    st.markdown("""
    <div style='text-align: center; color: #666;'>
        <p>Built with ❤️ using Python, Pandas, Streamlit, and Plotly</p>
    </div>
    """, unsafe_allow_html=True)





# Add a footer fixed at the bottom
st.markdown(
    """
    <style>
    .footer {
        position: fixed;
        left: 0;
        bottom: 0;
        width: 100%;
        background-color: #054573;
        color: #e4e4ed;
        text-align: center;
        padding: 10px 0;
        font-size: 16px;
        box-shadow: 0 -1px 5px rgba(0,0,0,0.1);
    }
    </style>
    <div class="footer">
        © 2025 Mujakkir Ahmad | mujakkir.dv@gmail.com | All Rights Reserved
    </div>
    """,
    unsafe_allow_html=True
)