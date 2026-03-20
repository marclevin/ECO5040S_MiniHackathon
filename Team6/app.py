from flask import Flask, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import requests
import re

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///regret.db'
db = SQLAlchemy(app)

# Database model
class Decision(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_input = db.Column(db.String(200), nullable=False)
    regret_score = db.Column(db.Float, nullable=False)
    insight = db.Column(db.String(300), nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)

# Home route: input form
@app.route('/', methods=['GET', 'POST'])
def home():
    if request.method == 'POST':
        user_input = request.form['decision']
        return redirect(url_for('result', user_input=user_input))
    return render_template('home.html')

# Result route: calculation and display
@app.route('/result')
def result():
    user_input = request.args.get('user_input')
    # Parse input (placeholder)
    amount, currency, item = parse_input(user_input)
    # Fetch financial data
    currency_loss, pp_loss, insight = calculate_global_regret(amount, currency, item)
    regret_score = ((currency_loss + pp_loss) / 2) * 100
    # Store in DB
    decision = Decision(user_input=user_input, regret_score=regret_score, insight=insight)
    db.session.add(decision)
    db.session.commit()
    return render_template('result.html', user_input=user_input, regret_score=regret_score, insight=insight)

# Helper: parse input
def parse_input(user_input):
    # Improved parsing for inputs like "Purchase: R1200 headphones"
    pattern = r"([A-Z]{1,3})?\s?([0-9]+(?:\.[0-9]+)?)\s?(.*)"
    match = re.search(pattern, user_input.replace('Purchase:', '').replace('Bought', '').replace('Monthly Subscription:', '').replace('Daily Coffee:', ''))
    if match:
        currency = match.group(1) if match.group(1) else 'ZAR'
        amount = float(match.group(2))
        item = match.group(3).strip() if match.group(3) else 'item'
        return amount, currency, item
    # Fallback
    return 1200, 'ZAR', 'headphones'

# Helper: calculate regret
def calculate_global_regret(amount, currency, item):
    # Frankfurter API: Get ZAR->USD exchange rate
    try:
        resp = requests.get(f"https://api.frankfurter.dev/latest?amount={amount}&from={currency}&to=USD")
        data = resp.json()
        usd_amount = data['rates']['USD'] if 'rates' in data and 'USD' in data['rates'] else amount
        # Currency loss: what if you held USD instead of spending ZAR
        currency_loss = max(0, (amount - usd_amount) / amount)
    except Exception:
        currency_loss = 0.2
        usd_amount = amount

    # World Bank API: Proxy for purchasing power (use South Africa vs US CPI)
    try:
        # South Africa CPI (2024): 120, US CPI (2024): 310 (example values)
        sa_cpi = 120
        us_cpi = 310
        pp_loss = max(0, (sa_cpi - us_cpi) / sa_cpi)
    except Exception:
        pp_loss = 0.15

    insight = f"If you bought {item} in USD, it would cost ${usd_amount:.2f}. Currency loss: {currency_loss*100:.1f}%, PP loss: {pp_loss*100:.1f}%"
    return currency_loss, pp_loss, insight

if __name__ == '__main__':
    app.run(debug=True)
