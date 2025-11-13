import sqlite3
import uuid
import bcrypt
from database import connect_db, create_tables

def populate_data():
    """
    Inserts 3 Modules, each with 6 Lessons (2 Easy, 2 Medium, 2 Hard).
    Total: 18 Lessons.
    [NEW] Populates detailed feedback for every incorrect option.
    """
    conn = connect_db()
    cursor = conn.cursor()
    
    print("Populating database with 18 Lessons and detailed AI feedback...")

    # --- Clear existing data to avoid duplicates ---
    tables = [
        'Progress', 'Response', 'Misconception_Log', 'Option', 'Question', 'Quiz', 'Lesson', 'Module', 'User'
    ]
    for table in tables:
        cursor.execute(f"DELETE FROM {table};")

    # --- 1. Create Default User ---
    user_id = str(uuid.uuid4())
    hashed_pw = bcrypt.hashpw('123'.encode('utf-8'), bcrypt.gensalt())
    
    cursor.execute(
        "INSERT INTO User (user_id, username, email, password_hash) VALUES (?, ?, ?, ?)",
        (user_id, 'student', 'student@test.com', hashed_pw)
    )

    # --- 2. Define Full Curriculum (3 Modules * 6 Lessons each) ---
    # Structure: (Module Title, [ (Lesson Title, Lesson Difficulty, [ (Question Text, [ (Option Text, is_correct, label, feedback) ]) ]) ])
    full_curriculum = [
        # MODULE 1: BUDGETING
        ("Module 1: Budgeting Basics", [
            # Easy
            ("L1.1: Needs vs. Wants", "Easy", [
                ("Q1: Which is a 'Need'?", [
                    ("Groceries", True, None, None),
                    ("Netflix", False, "Wants vs Needs", "You chose 'Netflix', a 'Want' for entertainment. The correct answer 'Groceries' is a 'Need' because it's essential for survival."),
                    ("Concert Tickets", False, "Wants vs Needs", "You chose 'Concert Tickets', a 'Want' for leisure. The correct answer 'Groceries' is a 'Need' because it's essential for survival.")
                ]),
                ("Q2: Which is a 'Want'?", [
                    ("Dining Out", True, None, None),
                    ("Rent", False, "Wants vs Needs", "You chose 'Rent', which is a 'Need' for shelter. The correct answer 'Dining Out' is a 'Want' as it's a non-essential luxury."),
                    ("Electricity Bill", False, "Wants vs Needs", "You chose 'Electricity Bill', a 'Need' for basic utilities. The correct answer 'Dining Out' is a 'Want' as it's a non-essential luxury.")
                ])
            ]),
            ("L1.2: The 50/30/20 Rule", "Easy", [
                ("Q1: What is the 50% for?", [
                    ("Needs", True, None, None),
                    ("Wants", False, "Rule Confusion", "You chose 'Wants', which is the 30% category. The 50% category is the largest and reserved for 'Needs' like rent and food."),
                    ("Savings", False, "Rule Confusion", "You chose 'Savings', which is the 20% category. The 50% category is the largest and reserved for 'Needs' like rent and food.")
                ]),
                ("Q2: What is the 20% for?", [
                    ("Savings/Debt", True, None, None),
                    ("Wants", False, "Rule Confusion", "You chose 'Wants', which is the 30% category. The 20% category is for your financial goals, like 'Savings/Debt' repayment."),
                    ("Needs", False, "Rule Confusion", "You chose 'Needs', which is the 50% category. The 20% category is for your financial goals, like 'Savings/Debt' repayment.")
                ])
            ]),
            # Medium
            ("L1.3: Zero-Based Budgeting", "Medium", [
                ("Q1: What is the goal of Zero-Based Budgeting?", [
                    ("Income - Expenses = 0", True, None, None),
                    ("Spending zero dollars", False, "Term Misinterpretation", "This is a common literal misinterpretation; the 'zero' refers to the remainder. The goal is to assign every dollar a job, making 'Income - Expenses = 0'."),
                    ("Saving nothing", False, "Savings Neglect", "This is incorrect; 'Saving' is a valid job you assign money to. The goal is to assign every dollar a job, making 'Income - Expenses = 0'.")
                ]),
                ("Q2: This method forces you to...", [
                    ("Justify every dollar", True, None, None),
                    ("Use cash only", False, "Method Confusion", "You're thinking of the 'Envelope System'. Zero-Based Budgeting is about accounting, not the tool, forcing you to 'Justify every dollar'."),
                    ("Ignore income", False, "Term Misinterpretation", "This is incorrect; this method is entirely dependent on your income. The goal is to 'Justify every dollar' you earn and assign it a job.")
                ])
            ]),
            ("L1.4: Fixed vs. Variable Expenses", "Medium", [
                ("Q1: What is a 'fixed expense'?", [
                    ("Rent", True, None, None),
                    ("Groceries", False, "Fixed vs Variable", "You chose 'Groceries', which is a 'variable' expense because the amount changes. 'Rent' is 'fixed' because it stays the same each month."),
                    ("Gasoline", False, "Fixed vs Variable", "You chose 'Gasoline', which is a 'variable' expense as it depends on use and price. 'Rent' is 'fixed' because it stays the same each month.")
                ]),
                ("Q2: What is a 'variable expense'?", [
                    ("Entertainment", True, None, None),
                    ("Car Payment", False, "Fixed vs Variable", "You chose 'Car Payment', which is a 'fixed' expense (a set monthly amount). 'Entertainment' is 'variable' because you control how much you spend."),
                    ("Student Loan Payment", False, "Fixed vs Variable", "You chose 'Student Loan Payment', which is 'fixed' (a set monthly amount). 'Entertainment' is 'variable' because you control how much you spend.")
                ])
            ]),
            # Hard
            ("L1.5: Budgeting with Irregular Income", "Hard", [
                ("Q1: You're a freelancer. How should you budget?", [
                    ("Base it on your lowest-earning month", True, None, None),
                    ("Base it on your average income", False, "Optimism Bias", "Basing on 'average' income is risky; you'll be short on bad months. Budgeting on your 'lowest-earning month' ensures essentials are always covered."),
                    ("Base it on your best month", False, "High Risk", "This is very dangerous and leads to debt when you have a normal month. Always budget on your 'lowest-earning month' to ensure essentials are covered.")
                ]),
                ("Q2: With irregular income, what is the FIRST priority?", [
                    ("Building a larger emergency fund", True, None, None),
                    ("Investing in stocks", False, "Priority Error", "Investing is important, but it comes *after* stability. With irregular income, a 'larger emergency fund' is the top priority to survive lean months."),
                    ("Maximizing 'wants'", False, "Priority Error", "This is the opposite of the correct strategy. You must secure essentials first by 'building a larger emergency fund' to cover income gaps.")
                ])
            ]),
            ("L1.6: Sinking Funds", "Hard", [
                ("Q1: A Sinking Fund is for...", [
                    ("A specific, non-emergency, future expense", True, None, None),
                    ("A surprise medical bill", False, "Sinking vs Emergency", "A 'surprise' bill is an 'Emergency'. A 'Sinking Fund' is for a *known* future expense, like new tires or a holiday."),
                    ("Paying monthly rent", False, "Sinking vs Budget", "Rent is a regular monthly bill, part of your main budget. A 'Sinking Fund' is for a *specific* future expense, not a recurring one.")
                ]),
                ("Q2: Scenario: You need $2,400 for a car repair in 12 months. How much should you save to a sinking fund monthly?", [
                    ("$200", True, None, None),
                    ("$100", False, "Calculation Error", "This would only save $1,200 in 12 months. The correct calculation is $2,400 / 12 months = $200 per month."),
                    ("$2400", False, "Misunderstanding", "This is the total amount, not the monthly contribution. You need to divide the total ($2,400) by the timeframe (12 months) to get $200.")
                ])
            ]),
        ]),
        
        # MODULE 2: SAVING
        ("Module 2: Smart Saving", [
            # Easy
            ("L2.1: What is an Emergency Fund?", "Easy", [
                ("Q1: An emergency fund is for...", [
                    ("Unexpected job loss", True, None, None),
                    ("A planned vacation", False, "Goal Confusion", "A vacation is a 'Want' you save for separately (e.g., in a Sinking Fund). An E-Fund is for true emergencies, like 'unexpected job loss'."),
                    ("Buying a new TV", False, "Goal Confusion", "A new TV is a 'Want' you save for. An E-Fund is strictly for emergencies you don't see coming, like 'unexpected job loss'.")
                ]),
                ("Q2: Where should you keep it?", [
                    ("A liquid, high-yield savings account", True, None, None),
                    ("The stock market", False, "Liquidity/Risk Confusion", "This is too risky; you might have to sell at a loss if an emergency hits. An E-Fund must be 'liquid' (easy to access) and safe, like in a HYSA."),
                    ("Under your mattress", False, "Inflation Loss", "While 'liquid', this is unsafe and loses buying power to inflation. A 'high-yield savings account' is both safe and earns some interest.")
                ])
            ]),
            ("L2.2: What is a HYSA?", "Easy", [
                ("Q1: What does 'HYSA' stand for?", [
                    ("High-Yield Savings Account", True, None, None),
                    ("Hourly-Yield Stock Account", False, "Term Misinterpretation", "This term is incorrect. 'HYSA' stands for 'High-Yield Savings Account', which is a simple bank account, not a stock."),
                    ("Hedged Yearly Security Asset", False, "Term Misinterpretation", "This term is incorrect. 'HYSA' stands for 'High-Yield Savings Account', a safe bank account that pays high interest.")
                ]),
                ("Q2: What is the main benefit of a HYSA?", [
                    ("Higher interest rate than normal savings", True, None, None),
                    ("Guaranteed stock market returns", False, "Risk Myth", "A HYSA is a *savings account*, not an investment; it doesn't have stock returns. Its benefit is a 'higher interest rate' than traditional savings."),
                    ("A free debit card", False, "Feature Confusion", "Many accounts offer this. The *defining* benefit of a HYSA is the 'higher interest rate' it pays on your cash.")
                ])
            ]),
            # Medium
            ("L2.3: Automation & 'Pay Yourself First'", "Medium", [
                ("Q1: 'Pay yourself first' means...", [
                    ("Auto-transfer to savings on payday", True, None, None),
                    ("Buy luxuries before bills", False, "Term Misinterpretation", "This is the opposite of the concept. 'Pay yourself first' means treating savings as a bill and setting money aside *before* you spend on wants."),
                    ("Only spend on yourself", False, "Term Misinterpretation", "This is incorrect. 'Pay yourself first' is a saving strategy: 'Auto-transfer to savings on payday' *before* you budget for other spending.")
                ]),
                ("Q2: The benefit of automation is...", [
                    ("It builds habits by removing willpower", True, None, None),
                    ("It earns higher interest", False, "Causation Error", "Automation itself doesn't change the interest rate. Its benefit is psychological: 'It builds habits by removing willpower' and makes saving consistent."),
                    ("It's the only way to save", False, "Myth", "This is untrue; you can manually save. Automation is just a powerful *tool* that 'builds habits by removing willpower'.")
                ])
            ]),
            ("L2.4: Short-Term vs. Long-Term Goals", "Medium", [
                ("Q1: 'Buying a house in 5 years' is a...", [
                    ("Long-term goal", True, None, None),
                    ("Short-term goal", False, "Time Horizon Error", "Short-term goals are typically 1-3 years. A 5-year goal is considered 'Long-term', which affects *how* you save for it."),
                    ("Sinking fund", False, "Tool vs Goal", "A sinking fund is a *tool* you might use for this. The goal itself is 'Long-term' because of the 5-year timeline.")
                ]),
                ("Q2: Where should you save for a goal 1 year away?", [
                    ("A HYSA or CD", True, None, None),
                    ("The S&P 500", False, "Risk Mismatch", "This is too risky for a short-term goal; the market could crash. You need a safe, liquid option like a 'HYSA or CD' to protect your principal."),
                    ("A 401(k)", False, "Tool Misalignment", "A 401(k) is for retirement (very long-term) and has tax penalties for early withdrawal. A 'HYSA or CD' is the correct tool for this short-term goal.")
                ])
            ]),
            # Hard
            ("L2.5: Calculating Your Emergency Fund", "Hard", [
                ("Q1: Scenario: Your monthly 'Needs' are $2000, 'Wants' are $1000. What is your 6-month emergency fund target?", [
                    ("$12,000 (6 x Needs)", True, None, None),
                    ("$18,000 (6 x Total Expenses)", False, "Over-Saving", "This includes 'Wants', which you'd cut in an emergency. The fund should cover 'Needs', so the correct target is $12,000 (6 x $2000)."),
                    ("$6,000 (6 x Wants)", False, "Under-Saving", "You're saving for the wrong things. The fund must cover 'Needs' (like rent), not 'Wants', making the target $12,000 (6 x $2000).")
                ]),
                ("Q2: If you have unstable income (e.g., freelancer), your fund should be...", [
                    ("Larger, maybe 9-12 months of Needs", True, None, None),
                    ("Smaller, you need the cash now", False, "Risk Mismatch", "This is dangerous; needing cash now is *why* you need a larger fund. An unstable income requires a *larger* (9-12 months) safety net."),
                    ("The same (3-6 months)", False, "Risk Underestimation", "A 3-6 month fund is for stable (W2) jobs. An unstable income has higher risk, so you need a 'Larger, 9-12 month' fund.")
                ])
            ]),
            ("L2.6: Impact of Inflation", "Hard", [
                ("Q1: If inflation is 3% and your savings account yields 1%, your 'real return' is...", [
                    ("-2%", True, None, None),
                    ("+1%", False, "Nominal vs Real", "You're only looking at the 'nominal' return (1%). 'Real return' is (Return - Inflation), so 1% - 3% = -2%. Your money is losing buying power."),
                    ("+4%", False, "Calculation Error", "You added instead of subtracting. 'Real return' is (Return - Inflation), so 1% - 3% = -2%. Your money is losing buying power.")
                ]),
                ("Q2: Inflation harms...", [
                    ("Cash savings", True, None, None),
                    ("Stocks", False, "Inflation Hedge", "Stocks (representing companies) often rise with inflation as companies raise prices. 'Cash savings' are harmed most as their buying power directly decreases."),
                    ("Real Estate", False, "Inflation Hedge", "Real Estate (like property) is a physical asset whose value and rents typically rise with inflation. 'Cash savings' are harmed most.")
                ])
            ]),
        ]),

        # MODULE 3: INVESTING
        ("Module 3: Investing & Growth", [
            # Easy
            ("L3.1: What is a Stock?", "Easy", [
                ("Q1: A 'stock' represents...", [
                    ("Ownership in a company", True, None, None),
                    ("A loan to a company", False, "Stock vs Bond", "You're describing a 'Bond'. A 'stock' isn't a loan; it represents partial 'ownership in a company'."),
                    ("A bank deposit", False, "Stock vs Savings", "You're describing a 'savings account'. A 'stock' is an investment representing 'ownership in a company'.")
                ]),
                ("Q2: How do you make money from stocks?", [
                    ("Price appreciation and/or dividends", True, None, None),
                    ("Fixed interest payments", False, "Stock vs Bond", "You're describing 'Bonds', which pay fixed interest. 'Stocks' make money when their price rises (appreciation) or they pay out profits (dividends)."),
                    ("You always make money", False, "Risk Myth", "This is false; stocks have risk and you can lose money. You *hope* to make money from 'price appreciation and/or dividends'.")
                ])
            ]),
            ("L3.2: What is a Bond?", "Easy", [
                ("Q1: A 'bond' represents...", [
                    ("A loan to a company/govt", True, None, None),
                    ("Ownership in a company", False, "Stock vs Bond", "You're describing a 'Stock'. A 'bond' isn't ownership; it's a 'loan to a company/govt' in exchange for interest payments."),
                    ("A piece of real estate", False, "Definition Error", "This is a physical asset, not a bond. A 'bond' is a financial instrument representing 'a loan to a company/govt'.")
                ]),
                ("Q2: Compared to stocks, bonds are generally...", [
                    ("Lower risk, lower reward", True, None, None),
                    ("Higher risk, higher reward", False, "Risk Assessment Error", "This describes 'Stocks'. 'Bonds' are debt instruments and are generally considered 'lower risk, lower reward'."),
                    ("Guaranteed profit", False, "Risk Myth", "No investment is guaranteed (companies can default). Bonds are just 'lower risk, lower reward' than stocks.")
                ])
            ]),
            # Medium
            ("L3.3: ETFs vs. Mutual Funds", "Medium", [
                ("Q1: An ETF is...", [
                    ("A basket of stocks/bonds", True, None, None),
                    ("A single company's stock", False, "Definition Error", "This is just a stock (e.g., Apple). An ETF is a 'basket' containing *many* stocks or bonds in one share."),
                    ("A type of savings account", False, "Definition Error", "An ETF is an *investment* traded on the stock market, not a bank account. It's a 'basket of stocks/bonds'.")
                ]),
                ("Q2: A key benefit of an S&P 500 ETF is...", [
                    ("Instant diversification", True, None, None),
                    ("It beats the market", False, "Active vs Passive", "An S&P 500 ETF *is* the market; it's designed to *match* it. Its benefit is 'instant diversification' across 500 companies."),
                    ("It has no risk", False, "Risk Myth", "An ETF still has market risk; if the 500 companies go down, so does the ETF. Its main benefit is 'instant diversification'.")
                ])
            ]),
            ("L3.4: Risk Tolerance", "Medium", [
                ("Q1: 'Risk Tolerance' is your...", [
                    ("Emotional and financial ability to handle losses", True, None, None),
                    ("Guaranteed profit level", False, "Term Misinterpretation", "This term is incorrect. 'Risk Tolerance' is not about guarantees; it's about your 'ability to handle losses' without panicking."),
                    ("Age", False, "Factor vs Definition", "Age is a *factor* that *influences* your risk tolerance, but it's not the definition. The definition is your 'ability to handle losses'.")
                ]),
                ("Q2: A young investor (20s) generally has...", [
                    ("High risk tolerance", True, None, None),
                    ("Low risk tolerance", False, "Time Horizon Error", "A 20-year-old has a long time (time horizon) to recover from losses. This *allows* them to have a 'high risk tolerance'."),
                    ("No risk tolerance", False, "Time Horizon Error", "This is incorrect. A long time horizon (decades) means a young person can afford to take risks, giving them 'high risk tolerance'.")
                ])
            ]),
            # Hard
            ("L3.5: Diversification vs. Asset Allocation", "Hard", [
                ("Q1: 'Asset Allocation' is...", [
                    ("The mix between stocks, bonds, and cash", True, None, None),
                    ("Buying many stocks in one sector (e.g., tech)", False, "Diversification Error", "This is 'concentration risk', not allocation. 'Asset Allocation' is the high-level mix *between* asset types (stocks, bonds, cash)."),
                    ("Picking only one stock", False, "Definition Error", "This is the opposite ('concentration'). 'Asset Allocation' is the strategic mix *between* asset types (stocks, bonds, cash).")
                ]),
                ("Q2: 'Diversification' is...", [
                    ("Spreading risk within an asset class (e.g., many stocks)", True, None, None),
                    ("Putting all money in a savings account", False, "Definition Error", "This is 'safety', not diversification. 'Diversification' is spreading risk *within* an asset class (e.g., 500 stocks instead of 1)."),
                    ("The same as Asset Allocation", False, "Concept Confusion", "They are related but different. Asset Allocation is the *mix* (stocks vs bonds). Diversification is *spreading risk* (many stocks vs one stock).")
                ])
            ]),
            ("L3.6: Bull vs. Bear Markets (Scenario)", "Hard", [
                ("Q1: Scenario: The market drops 25% over 6 months. This is a...", [
                    ("Bear Market", True, None, None),
                    ("Bull Market", False, "Terminology Swap", "A 'Bull Market' is a rising market. A significant, sustained drop of 20%+ is a 'Bear Market'."),
                    ("Market Correction", False, "Severity Mismatch", "A 'Correction' is typically a smaller drop (10-19%). A 25% drop is severe enough to be called a 'Bear Market'.")
                ]),
                ("Q2: In a Bear Market, a long-term investor should...", [
                    ("Keep investing (or buy more)", True, None, None),
                    ("Sell everything to avoid losses", False, "Panic Selling", "This is the worst mistake: 'selling low'. A long-term investor sees this as a 'sale' and should 'keep investing' to buy at lower prices."),
                    ("Stop investing and wait", False, "Timing the Market", "This is 'timing the market', which is guessing. A long-term investor sticks to their plan and should 'keep investing' consistently.")
                ])
            ]),
        ])
    ]


    # --- 3. Insert Data into DB ---
    for mod_title, lessons in full_curriculum:
        mod_id = str(uuid.uuid4())
        cursor.execute("INSERT INTO Module (module_id, title, description) VALUES (?, ?, ?)", 
                       (mod_id, mod_title, f"Lessons on {mod_title.split(':')[1].strip()}"))
        
        # Initialize empty progress for the student
        cursor.execute(
            "INSERT INTO Progress (progress_id, user_id, module_id) VALUES (?, ?, ?)",
            (str(uuid.uuid4()), user_id, mod_id)
        )
        
        for les_title, les_difficulty, questions in lessons:
            les_id = str(uuid.uuid4())
            cursor.execute(
                "INSERT INTO Lesson (lesson_id, module_id, title, difficulty) VALUES (?, ?, ?, ?)",
                (les_id, mod_id, les_title, les_difficulty)
            )
            
            quiz_id = str(uuid.uuid4())
            cursor.execute(
                "INSERT INTO Quiz (quiz_id, lesson_id, title) VALUES (?, ?, ?)",
                (quiz_id, les_id, f"{les_title.split(' ')[0]} Quiz")
            )
            
            for q_text, options in questions:
                q_id = str(uuid.uuid4())
                cursor.execute(
                    "INSERT INTO Question (question_id, quiz_id, question_text) VALUES (?, ?, ?)",
                    (q_id, quiz_id, q_text)
                )
                
                for opt_text, is_correct, mis_label, feedback in options:
                    opt_id = str(uuid.uuid4())
                    # [MODIFIED] Insert the new feedback columns
                    cursor.execute(
                        """
                        INSERT INTO Option (option_id, question_id, option_text, is_correct, misconception_label, feedback_explanation) 
                        VALUES (?, ?, ?, ?, ?, ?)
                        """,
                        (opt_id, q_id, opt_text, is_correct, mis_label, feedback)
                    )

    conn.commit()
    conn.close()
    print("Database populated with 18 Lessons and detailed AI feedback.")

if __name__ == "__main__":
    create_tables()
    populate_data()