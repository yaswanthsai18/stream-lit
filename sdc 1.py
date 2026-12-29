
import streamlit as st
import pandas as pd
from datetime import date, timedelta
import calendar

# =========================================================
# PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="SpendWise | Expense Tracker",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =========================================================
# CUSTOM CSS
# =========================================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
}

.stApp {
    background: #F5F7FB;
}

[data-testid="stSidebar"] {
    background: #101828;
}

[data-testid="stSidebar"] * {
    color: #F9FAFB !important;
}

[data-testid="stSidebar"] .stRadio label {
    font-size: 15px;
}

.main-title {
    font-size: 32px;
    font-weight: 800;
    color: #172033;
    margin-bottom: 2px;
}

.subtitle {
    color: #778197;
    font-size: 14px;
    margin-bottom: 25px;
}

.metric-card {
    background: white;
    border: 1px solid #E9EDF4;
    border-radius: 15px;
    padding: 20px;
    min-height: 125px;
    box-shadow: 0 3px 12px rgba(20,35,60,0.035);
}

.metric-label {
    font-size: 13px;
    color: #7B8498;
    font-weight: 600;
}

.metric-value {
    font-size: 27px;
    font-weight: 800;
    color: #172033;
    margin-top: 12px;
}

.metric-icon {
    font-size: 23px;
    margin-bottom: 8px;
}

.section-title {
    font-size: 20px;
    font-weight: 750;
    color: #172033;
    margin-top: 22px;
    margin-bottom: 12px;
}

.info-card {
    background: white;
    border: 1px solid #E9EDF4;
    border-radius: 14px;
    padding: 20px;
}

.budget-progress {
    background: #E8EDF5;
    border-radius: 20px;
    height: 12px;
    width: 100%;
    overflow: hidden;
}

.stButton > button {
    border-radius: 9px;
    font-weight: 600;
}

div[data-testid="stForm"] {
    background: white;
    padding: 22px;
    border-radius: 15px;
    border: 1px solid #E9EDF4;
}

[data-testid="stMetric"] {
    background: white;
    padding: 15px;
    border-radius: 12px;
    border: 1px solid #E9EDF4;
}

hr {
    border-color: #E9EDF4;
}
</style>
""", unsafe_allow_html=True)


# =========================================================
# SESSION STATE INITIALIZATION
# =========================================================

if "expenses" not in st.session_state:
    st.session_state.expenses = []

if "monthly_budgets" not in st.session_state:
    st.session_state.monthly_budgets = {}

if "next_id" not in st.session_state:
    st.session_state.next_id = 1


# =========================================================
# CONSTANTS
# =========================================================

CATEGORIES = [
    "Food",
    "Travel",
    "Shopping",
    "Bills",
    "Entertainment",
    "Healthcare",
    "Education",
    "Others"
]

PAYMENT_METHODS = [
    "Cash",
    "UPI",
    "Credit Card",
    "Debit Card",
    "Net Banking"
]

CATEGORY_ICONS = {
    "Food": "🍔",
    "Travel": "🚗",
    "Shopping": "🛍️",
    "Bills": "💡",
    "Entertainment": "🎬",
    "Healthcare": "🏥",
    "Education": "📚",
    "Others": "📦"
}


# =========================================================
# HELPER FUNCTIONS
# =========================================================

def get_dataframe():
    """Convert session state expenses into a DataFrame."""
    df = pd.DataFrame(st.session_state.expenses)

    if not df.empty:
        df["Date"] = pd.to_datetime(df["Date"]).dt.date
        df["Amount"] = pd.to_numeric(df["Amount"])

    return df


def format_currency(amount):
    return f"₹{amount:,.2f}"


def get_month_key(selected_date):
    return selected_date.strftime("%Y-%m")


def get_month_expenses():
    df = get_dataframe()

    if df.empty:
        return df

    today = date.today()

    return df[
        (df["Date"].apply(lambda x: x.year == today.year)) &
        (df["Date"].apply(lambda x: x.month == today.month))
    ].copy()


def add_metric(label, value, icon):
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-icon">{icon}</div>
        <div class="metric-label">{label}</div>
        <div class="metric-value">{value}</div>
    </div>
    """, unsafe_allow_html=True)


def page_header(title, description):
    st.markdown(
        f'<div class="main-title">{title}</div>',
        unsafe_allow_html=True
    )
    st.markdown(
        f'<div class="subtitle">{description}</div>',
        unsafe_allow_html=True
    )


def section_title(title):
    st.markdown(
        f'<div class="section-title">{title}</div>',
        unsafe_allow_html=True
    )


def show_empty_message(message):
    st.info(message)


def create_expense_table(df):
    if df.empty:
        show_empty_message("No expenses found.")
        return

    display_df = df.copy()

    display_df["Category"] = display_df["Category"].apply(
        lambda x: f"{CATEGORY_ICONS.get(x, '📦')} {x}"
    )

    display_df["Amount"] = display_df["Amount"].apply(
        lambda x: format_currency(x)
    )

    display_df = display_df.sort_values("Date", ascending=False)

    st.dataframe(
        display_df[
            ["Name", "Amount", "Category", "Date", "Payment Method"]
        ],
        use_container_width=True,
        hide_index=True
    )


# =========================================================
# SIDEBAR NAVIGATION
# =========================================================

with st.sidebar:

    st.markdown("""
    <div style="padding: 15px 5px 25px 5px;">
        <div style="font-size:30px;font-weight:800;">
            💰 SpendWise
        </div>
        <div style="font-size:12px;color:#AAB4C5;">
            PERSONAL FINANCE MANAGER
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")

    page = st.radio(
        "NAVIGATION",
        [
            "📊 Dashboard",
            "➕ Add Expense",
            "📋 Expense History",
            "🎯 Monthly Budget"
        ],
        label_visibility="visible"
    )

    st.markdown("---")

    st.markdown(
        f"**📅 Today:** {date.today().strftime('%d %B %Y')}"
    )

    st.markdown(
        f"**🧾 Transactions:** {len(st.session_state.expenses)}"
    )

    st.markdown("---")

    st.caption("SpendWise v1.0 | Built with Streamlit")


# =========================================================
# DASHBOARD
# =========================================================

if page == "📊 Dashboard":

    page_header(
        "Financial Dashboard",
        "Track your spending, understand your habits and manage your money."
    )

    df = get_dataframe()

    if df.empty:

        st.info(
            "Welcome to SpendWise! You haven't added any expenses yet. "
            "Go to Add Expense to get started."
        )

        c1, c2, c3, c4 = st.columns(4)

        with c1:
            add_metric("Total Expenses", "₹0.00", "💰")

        with c2:
            add_metric("Average Expense", "₹0.00", "📈")

        with c3:
            add_metric("Highest Transaction", "₹0.00", "🏆")

        with c4:
            add_metric("Transactions", "0", "🧾")

    else:

        total = df["Amount"].sum()
        average = df["Amount"].mean()
        highest = df["Amount"].max()
        count = len(df)

        c1, c2, c3, c4 = st.columns(4)

        with c1:
            add_metric(
                "Total Expenses",
                format_currency(total),
                "💰"
            )

        with c2:
            add_metric(
                "Average Expense",
                format_currency(average),
                "📈"
            )

        with c3:
            add_metric(
                "Highest Transaction",
                format_currency(highest),
                "🏆"
            )

        with c4:
            add_metric(
                "Transactions",
                str(count),
                "🧾"
            )

        # -------------------------------------------------
        # BUDGET SUMMARY
        # -------------------------------------------------

        section_title("Monthly Budget Overview")

        today = date.today()
        month_key = get_month_key(today)

        budget = st.session_state.monthly_budgets.get(
            month_key, 0.0
        )

        monthly_df = get_month_expenses()

        monthly_total = (
            monthly_df["Amount"].sum()
            if not monthly_df.empty else 0
        )

        if budget > 0:

            remaining = budget - monthly_total
            percentage = (monthly_total / budget) * 100

            b1, b2, b3 = st.columns(3)

            b1.metric(
                "Monthly Budget",
                format_currency(budget)
            )

            b2.metric(
                "Spent This Month",
                format_currency(monthly_total)
            )

            b3.metric(
                "Remaining",
                format_currency(remaining)
            )

            st.progress(
                min(percentage / 100, 1.0)
            )

            st.caption(
                f"Budget utilization: {percentage:.1f}%"
            )

            if percentage >= 100:
                st.error("🚨 You have exceeded your monthly budget!")

            elif percentage >= 75:
                st.warning("⚠️ You have used 75% or more of your budget.")

            else:
                st.success("✅ Your spending is within your budget.")

        else:
            st.info(
                "No monthly budget configured. Visit Monthly Budget "
                "to set your spending limit."
            )

        # -------------------------------------------------
        # CHARTS
        # -------------------------------------------------

        section_title("Spending Analytics")

        chart1, chart2 = st.columns(2)

        # CATEGORY PIE CHART

        with chart1:

            st.markdown("#### 🥧 Category-wise Expenses")

            category_df = (
                df.groupby("Category")["Amount"]
                .sum()
                .reset_index()
            )

            category_df = category_df[
                category_df["Amount"] > 0
            ]

            if not category_df.empty:

                pie_spec = {
                    "mark": {
                        "type": "arc",
                        "innerRadius": 65,
                        "outerRadius": 125,
                        "tooltip": True
                    },
                    "encoding": {
                        "theta": {
                            "field": "Amount",
                            "type": "quantitative"
                        },
                        "color": {
                            "field": "Category",
                            "type": "nominal",
                            "legend": {
                                "orient": "bottom"
                            },
                            "scale": {
                                "scheme": "tableau10"
                            }
                        },
                        "tooltip": [
                            {
                                "field": "Category",
                                "type": "nominal"
                            },
                            {
                                "field": "Amount",
                                "type": "quantitative",
                                "format": ",.2f"
                            }
                        ]
                    },
                    "view": {
                        "stroke": None
                    }
                }

                st.vega_lite_chart(
                    category_df,
                    pie_spec,
                    use_container_width=True
                )

            # DAILY BAR CHART

        with chart2:

            st.markdown("#### 📊 Daily Expenses")

            today = date.today()

            start_date = today - timedelta(days=29)

            daily_df = df[
                (df["Date"] >= start_date) &
                (df["Date"] <= today)
            ].copy()

            if not daily_df.empty:

                daily_df["Day"] = daily_df["Date"].astype(str)

                daily_chart = (
                    daily_df.groupby("Day")["Amount"]
                    .sum()
                    .reset_index()
                )

                st.bar_chart(
                    daily_chart.set_index("Day"),
                    use_container_width=True,
                    height=300
                )

            else:
                show_empty_message(
                    "No expenses recorded in the last 30 days."
                )

        # -------------------------------------------------
        # MONTHLY TREND
        # -------------------------------------------------

        section_title("Monthly Spending Trend")

        monthly_data = df.copy()

        monthly_data["Month"] = monthly_data["Date"].apply(
            lambda x: x.strftime("%Y-%m")
        )

        monthly_chart = (
            monthly_data.groupby("Month")["Amount"]
            .sum()
            .reset_index()
            .sort_values("Month")
            .tail(6)
        )

        st.bar_chart(
            monthly_chart.set_index("Month"),
            use_container_width=True,
            height=300
        )

        # -------------------------------------------------
        # RECENT TRANSACTIONS
        # -------------------------------------------------

        section_title("Recent Transactions")

        recent_df = df.sort_values(
            "Date", ascending=False
        ).head(5)

        create_expense_table(recent_df)


# =========================================================
# ADD EXPENSE
# =========================================================

elif page == "➕ Add Expense":

    page_header(
        "Add New Expense",
        "Record your daily spending and keep your financial records organized."
    )

    st.markdown("### 📝 Expense Details")

    with st.form("expense_form", clear_on_submit=True):

        col1, col2 = st.columns(2)

        with col1:

            expense_name = st.text_input(
                "Expense Name",
                placeholder="Example: Lunch, Petrol, Shopping"
            )

            amount = st.number_input(
                "Amount (₹)",
                min_value=0.0,
                value=0.0,
                step=50.0,
                format="%.2f"
            )

            category = st.selectbox(
                "Category",
                CATEGORIES
            )

        with col2:

            expense_date = st.date_input(
                "Expense Date",
                value=date.today(),
                max_value=date.today()
            )

            payment_method = st.selectbox(
                "Payment Method",
                PAYMENT_METHODS
            )

        st.markdown("---")

        submitted = st.form_submit_button(
            "➕ Add Expense",
            use_container_width=True,
            type="primary"
        )

        if submitted:

            if not expense_name.strip():

                st.error("Please enter an expense name.")

            elif amount <= 0:

                st.error("Amount must be greater than zero.")

            else:

                new_expense = {
                    "ID": st.session_state.next_id,
                    "Name": expense_name.strip(),
                    "Amount": float(amount),
                    "Category": category,
                    "Date": expense_date,
                    "Payment Method": payment_method
                }

                st.session_state.expenses.append(
                    new_expense
                )

                st.session_state.next_id += 1

                st.success(
                    f"Successfully added {expense_name} "
                    f"for {format_currency(amount)}!"
                )

                st.rerun()

    # QUICK SUMMARY

    df = get_dataframe()

    section_title("Your Expense Summary")

    if not df.empty:

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Total Expenses",
            format_currency(df["Amount"].sum())
        )

        col2.metric(
            "Total Transactions",
            len(df)
        )

        col3.metric(
            "Categories Used",
            df["Category"].nunique()
        )

    else:

        show_empty_message(
            "Your expense records will appear here after adding transactions."
        )


# =========================================================
# EXPENSE HISTORY
# =========================================================

elif page == "📋 Expense History":

    page_header(
        "Expense History",
        "Search, filter, review and delete your transactions."
    )

    df = get_dataframe()

    if df.empty:

        show_empty_message(
            "No transactions available. Add your first expense to view history."
        )

    else:

        # SEARCH

        section_title("🔍 Search & Filters")

        search_col, category_col, payment_col = st.columns(3)

        with search_col:

            search_text = st.text_input(
                "Search Expense",
                placeholder="Enter expense name..."
            )

        with category_col:

            selected_category = st.selectbox(
                "Category Filter",
                ["All Categories"] + CATEGORIES
            )

        with payment_col:

            selected_payment = st.selectbox(
                "Payment Method",
                ["All Methods"] + PAYMENT_METHODS
            )

        min_date = df["Date"].min()
        max_date = df["Date"].max()

        date_range = st.date_input(
            "Select Date Range",
            value=(min_date, max_date),
            min_value=min_date,
            max_value=max_date
        )

        filtered_df = df.copy()

        # SEARCH FILTER

        if search_text.strip():

            filtered_df = filtered_df[
                filtered_df["Name"].str.contains(
                    search_text.strip(),
                    case=False,
                    na=False,
                    regex=False
                )
            ]

        # CATEGORY FILTER

        if selected_category != "All Categories":

            filtered_df = filtered_df[
                filtered_df["Category"] == selected_category
            ]

        # PAYMENT FILTER

        if selected_payment != "All Methods":

            filtered_df = filtered_df[
                filtered_df["Payment Method"] == selected_payment
            ]

        # DATE FILTER

        if isinstance(date_range, (tuple, list)) and len(date_range) == 2:

            start_date, end_date = date_range

            filtered_df = filtered_df[
                (filtered_df["Date"] >= start_date) &
                (filtered_df["Date"] <= end_date)
            ]

        section_title("Transaction Records")

        col1, col2 = st.columns(2)

        col1.metric(
            "Matching Transactions",
            len(filtered_df)
        )

        col2.metric(
            "Filtered Total",
            format_currency(
                filtered_df["Amount"].sum()
            )
        )

        create_expense_table(filtered_df)

        # CSV DOWNLOAD

        st.markdown("---")

        csv_data = filtered_df.to_csv(
            index=False
        ).encode("utf-8")

        st.download_button(
            label="⬇️ Download Filtered CSV",
            data=csv_data,
            file_name="expense_history.csv",
            mime="text/csv",
            use_container_width=True
        )

        # DELETE EXPENSE

        section_title("🗑️ Delete Expense")

        expense_options = {
            (
                f"ID {row['ID']} | {row['Name']} | "
                f"{format_currency(row['Amount'])} | "
                f"{row['Date']}"
            ): row["ID"]
            for _, row in df.iterrows()
        }

        selected_expense = st.selectbox(
            "Select an expense to delete",
            list(expense_options.keys())
        )

        if st.button(
            "🗑️ Delete Selected Expense",
            type="primary",
            use_container_width=True
        ):

            selected_id = expense_options[selected_expense]

            st.session_state.expenses = [
                expense
                for expense in st.session_state.expenses
                if expense["ID"] != selected_id
            ]

            st.success("Expense deleted successfully!")

            st.rerun()

        # DOWNLOAD ALL EXPENSES

        st.markdown("---")

        all_csv = df.to_csv(
            index=False
        ).encode("utf-8")

        st.download_button(
            "⬇️ Download All Expenses",
            data=all_csv,
            file_name="all_expenses.csv",
            mime="text/csv"
        )


# =========================================================
# MONTHLY BUDGET
# =========================================================

elif page == "🎯 Monthly Budget":

    page_header(
        "Monthly Budget Manager",
        "Set a spending limit and monitor your monthly financial activity."
    )

    today = date.today()

    month_key = get_month_key(today)

    monthly_df = get_month_expenses()

    spent = (
        monthly_df["Amount"].sum()
        if not monthly_df.empty else 0
    )

    current_budget = st.session_state.monthly_budgets.get(
        month_key, 0.0
    )

    section_title("🎯 Set Your Monthly Budget")

    with st.form("budget_form"):

        budget_amount = st.number_input(
            "Monthly Budget (₹)",
            min_value=0.0,
            value=float(current_budget),
            step=500.0,
            format="%.2f"
        )

        budget_submitted = st.form_submit_button(
            "Save Monthly Budget",
            use_container_width=True,
            type="primary"
        )

        if budget_submitted:

            if budget_amount <= 0:

                st.error("Please enter a budget greater than zero.")

            else:

                st.session_state.monthly_budgets[
                    month_key
                ] = float(budget_amount)

                st.success("Monthly budget saved successfully!")

                st.rerun()

    # BUDGET ANALYSIS

    section_title(
        f"📊 {today.strftime('%B %Y')} Budget Analysis"
    )

    current_budget = st.session_state.monthly_budgets.get(
        month_key, 0.0
    )

    if current_budget > 0:

        remaining = current_budget - spent

        percentage = (spent / current_budget) * 100

        col1, col2, col3 = st.columns(3)

        with col1:
            add_metric(
                "Monthly Budget",
                format_currency(current_budget),
                "🎯"
            )

        with col2:
            add_metric(
                "Amount Spent",
                format_currency(spent),
                "💸"
            )

        with col3:
            add_metric(
                "Remaining Budget",
                format_currency(remaining),
                "💰"
            )

        st.markdown("### Budget Utilization")

        st.progress(
            min(percentage / 100, 1.0)
        )

        st.write(
            f"**{percentage:.1f}%** of your monthly budget used"
        )

        if percentage >= 100:

            st.error(
                "🚨 Budget Exceeded! Your expenses have crossed "
                "your monthly spending limit."
            )

        elif percentage >= 75:

            st.warning(
                "⚠️ Warning! You have used at least 75% "
                "of your monthly budget."
            )

        elif percentage >= 50:

            st.info(
                "You have used more than half of your monthly budget."
            )

        else:

            st.success(
                "Great! Your spending is under control."
            )

        # CATEGORY BREAKDOWN

        section_title("Monthly Category Breakdown")

        if not monthly_df.empty:

            budget_category = (
                monthly_df.groupby("Category")["Amount"]
                .sum()
                .reset_index()
                .sort_values("Amount", ascending=False)
            )

            budget_category["Amount"] = budget_category[
                "Amount"
            ].apply(format_currency)

            st.dataframe(
                budget_category,
                use_container_width=True,
                hide_index=True
            )

        else:

            show_empty_message(
                "No expenses recorded for this month yet."
            )

    else:

        st.info(
            "Set your monthly budget above to start tracking your spending."
        )


# =========================================================
# FOOTER
# =========================================================

st.markdown("---")

st.markdown(
    """
    <div style="text-align:center;color:#8A94A6;font-size:12px;padding:10px;">
        💰 SpendWise Expense Tracker |
        Built using Python, Streamlit & Pandas
        <br>
        Manage your money. Track your habits. Spend wisely.
    </div>
    """,
    unsafe_allow_html=True
)
