"""
Team6: Global Purchasing Power Regret - Blueprint
"""
import requests
import re
from flask import Blueprint, flash, render_template, request, redirect, url_for
from datetime import datetime


def create_team6_blueprint(app):
    """Create and configure Team6 blueprint."""
    
    from models import db, Team6Decision as Decision
    
    team6_bp = Blueprint('team6', __name__, template_folder='templates', static_folder='static')
    
    def parse_input(user_input):
        """Parse amount, currency and item from mixed free-form text."""
        text = (user_input or "").strip()
        cleaned = (
            text.replace('Purchase:', '')
            .replace('Bought', '')
            .replace('Monthly Subscription:', '')
            .replace('Daily Coffee:', '')
            .strip()
        )

        lowered = cleaned.lower()
        currency = None

        # Detect currency from symbols, codes, or words.
        if '$' in cleaned or re.search(r'\busd\b|\bdollar(?:s)?\b', lowered):
            currency = 'USD'
        elif re.search(r'\bzar\b|\brand\b', lowered) or re.search(r'(^|\s)r\s?\d', lowered):
            currency = 'ZAR'

        amount_match = re.search(r'([0-9]+(?:,[0-9]{3})*(?:\.[0-9]+)?)', cleaned)
        if amount_match:
            amount = float(amount_match.group(1).replace(',', ''))
        else:
            amount = 1200.0

        if currency is None:
            code_match = re.search(r'\b(USD|ZAR)\b', cleaned.upper())
            currency = code_match.group(1) if code_match else 'ZAR'

        item = re.sub(r'([A-Z]{3}|\$|R)?\s*[0-9]+(?:,[0-9]{3})*(?:\.[0-9]+)?', '', cleaned, flags=re.IGNORECASE).strip()
        item = item if item else 'item'
        return amount, currency, item

    def calculate_global_regret(amount, currency, item):
        """Calculate regret with direction-aware currency conversion."""
        from_currency = (currency or 'ZAR').upper()
        to_currency = 'ZAR' if from_currency == 'USD' else 'USD'

        try:
            resp = requests.get(
                f"https://api.frankfurter.app/latest?amount={amount}&from={from_currency}&to={to_currency}",
                timeout=8,
            )
            resp.raise_for_status()
            data = resp.json()
            converted_amount = data.get('rates', {}).get(to_currency, amount)
            rate = converted_amount / amount if amount else 1.0
        except Exception:
            flash('Error fetching exchange rate. Using fallback conversion values.')
            converted_amount = amount
            rate = 1.0

        # Symmetric exchange-pressure proxy in [0,1], regardless of direction.
        normalized_rate = rate if rate >= 1 else (1 / rate if rate > 0 else 1)
        currency_loss = min(1.0, max(0.0, (normalized_rate - 1) / normalized_rate))

        # Simple purchasing-power differential proxy.
        sa_cpi = 120
        us_cpi = 310
        pp_loss = max(0.0, (us_cpi - sa_cpi) / us_cpi)

        if from_currency == 'USD':
            insight = (
                f"You entered dollars, in rand, it would cost "
                f"R{converted_amount:,.2f}. Currency gap: {currency_loss*100:.1f}%, "
                f"PP loss: {pp_loss*100:.1f}%."
            )
        else:
            insight = (
                f"You entered rand, in dollars, it would cost "
                f"${converted_amount:,.2f}. Currency gap: {currency_loss*100:.1f}%, "
                f"PP loss: {pp_loss*100:.1f}%."
            )

        return currency_loss, pp_loss, insight

    @team6_bp.route('/', methods=['GET', 'POST'])
    def home():
        """Home route: input form."""
        if request.method == 'POST':
            user_input = request.form['decision']
            return redirect(url_for('team6.result', user_input=user_input))
        return render_template('team6/home.html')

    @team6_bp.route('/result')
    def result():
        """Result route: calculation and display."""
        user_input = request.args.get('user_input') or ''
        amount, currency, item = parse_input(user_input)
        currency_loss, pp_loss, insight = calculate_global_regret(amount, currency, item)
        regret_score = ((currency_loss + pp_loss) / 2) * 100
        decision = Decision()
        decision.user_input = user_input
        decision.regret_score = regret_score
        decision.insight = insight
        db.session.add(decision)
        db.session.commit()
        return render_template('team6/result.html', user_input=user_input, regret_score=regret_score, insight=insight)

    return team6_bp
