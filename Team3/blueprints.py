"""
Team3: Time Regret Calculator - Blueprint
"""
import re
import math
import requests
from datetime import datetime
from flask import Blueprint, render_template, request, redirect, url_for


def create_team3_blueprint(app):
    """Create and configure Team3 blueprint."""
    
    from models import db, Team3RegretEntry as RegretEntry
    
    import sys
    import os
    team3_path = os.path.dirname(os.path.abspath(__file__))
    if team3_path not in sys.path:
        sys.path.insert(0, team3_path)
    
    try:
        from categories.config import CATEGORY_META
    except ImportError:
        CATEGORY_META = {}
    
    team3_bp = Blueprint('team3', __name__, template_folder='templates', static_folder='static')
    
    def fetch_exchange_rate(base='USD', target='USD'):
        if base.upper() == target.upper():
            return 1.0
        try:
            response = requests.get(f'https://api.frankfurter.app/latest?from={base.upper()}&to={target.upper()}')
            response.raise_for_status()
            rate = response.json().get('rates', {}).get(target.upper())
            return float(rate) if rate is not None else None
        except Exception:
            return None

    def calc_future_value(amount, years, annual_rate=0.07):
        return amount * ((1 + annual_rate) ** years)

    def calc_years_to_goal(amount, goal, annual_rate=0.07):
        if amount <= 0:
            return float('inf')
        years = math.log(goal / amount) / math.log(1 + annual_rate)
        return max(0, round(years, 1))

    def regret_score(base_amount, potential_gain, years, recurring=False, loss_pct=0):
        opp_factor = min(1.0, potential_gain / (base_amount + 1e-9))
        if opp_factor < 0:
            opp_factor = min(1.0, abs(opp_factor))
        time_factor = min(1.0, years / 10) if years > 0 else 0
        habit_factor = 0.5 if recurring else 0.3
        loss_factor = min(1.0, abs(loss_pct) / 100)
        raw_score = (0.5 * opp_factor + 0.3 * time_factor + 0.2 * habit_factor + 0.1 * loss_factor) * 100
        score = max(0, min(100, raw_score))
        return round(score, 1)

    def score_label(score):
        if score <= 20:
            return 'Probably fine'
        if score <= 50:
            return 'Mild regret'
        if score <= 80:
            return 'Risky decision'
        return 'High regret'

    def parse_decision(raw_text):
        text = raw_text.strip().lower()
        
        # daily cost pattern
        m = re.search(r'\$?([0-9]+(?:\.[0-9]+)?)\s*(?:per\s*)?(?:day|daily|every day)', text)
        if m:
            daily = float(m.group(1))
            annual = daily * 365
            category = 'Time Regret: Daily Spending'
            insight = (f"You spend ${daily:.2f} daily -> ${annual:.2f} annually. "
                       "If invested at 7% for 10 years, this becomes much larger.")
            amount = annual
            years = 10
            future = calc_future_value(annual, years)
            potential_gain = future - annual
            score = regret_score(amount, potential_gain, years, recurring=True)
            return category, amount, score, insight, future, years

        # monthly subscription pattern
        m = re.search(r'\$?([0-9]+(?:\.[0-9]+)?)\s*(?:per\s*)?(?:month|mo|monthly)', text)
        if m:
            monthly = float(m.group(1))
            annual = monthly * 12
            category = 'Time Regret: Subscription'
            insight = (f"Your subscription costs ${monthly:.2f}/month -> ${annual:.2f}/year. "
                       "Over 5 years, that could be invested instead.")
            amount = annual
            years = 5
            future = calc_future_value(annual, years)
            potential_gain = future - annual
            score = regret_score(amount, potential_gain, years, recurring=True)
            return category, amount, score, insight, future, years

        # buy/sell investment regret pattern
        m = re.search(r'bought\s+([^\s]+)\s+at\s+\$?([0-9,]+(?:\.[0-9]+)?)\s+and\s+sold\s+at\s+\$?([0-9,]+(?:\.[0-9]+)?)', text)
        if m:
            asset = m.group(1)
            buy = float(m.group(2).replace(',', ''))
            sell = float(m.group(3).replace(',', ''))
            category = 'Time Regret: Trading Loss'
            loss = buy - sell
            pct_loss = (loss / buy) * 100 if buy != 0 else 0
            insight = (f"You bought {asset} at ${buy:.2f} and sold at ${sell:.2f}, a loss of ${loss:.2f} ({pct_loss:.1f}%).")
            amount = abs(loss)
            years = 3
            future = calc_future_value(amount, years)
            potential_gain = future - amount
            score = regret_score(abs(loss), potential_gain, years, recurring=False, loss_pct=pct_loss)
            return category, amount, score, insight, future, years

        # currency convert regret pattern
        m = re.search(r'converted\s+\$?([0-9,]+(?:\.[0-9]+)?)\s*(\w{3})\s+to\s+(\w{3})', text)
        if m:
            amount = float(m.group(1).replace(',', ''))
            from_cur = m.group(2).upper()
            to_cur = m.group(3).upper()
            category = 'Time Regret: Currency Exchange'
            rate = fetch_exchange_rate(from_cur, to_cur)
            if rate is None:
                insight = f"Could not fetch exchange rate for {from_cur}->{to_cur}."
                score = 20
                future = amount
                years = 1
            else:
                exchanged = amount * rate
                insight = (f"Converted {amount:.2f} {from_cur} -> {exchanged:.2f} {to_cur} at rate {rate:.4f}. "
                           "Relative fee + regret measured by currency risk.")
                opp = calc_future_value(amount, 3)
                potential_gain = opp - amount
                score = regret_score(amount, potential_gain, 3, recurring=False)
                future = exchanged
                years = 3
            return category, amount, score, insight, future, years

        # fallback one-time purchase pattern
        m = re.search(r'\$?([0-9]+(?:\.[0-9]+)?)', text)
        if m:
            amount = float(m.group(1))
            category = 'Time Regret: One-time Purchase'
            intention = 'luxury' if 'luxury' in text or 'expensive' in text else 'general'
            insight = (f"One-time expense ${amount:.2f} treated as {intention}. "
                       "Consider that investing this amount for 5 years could grow significantly.")
            years = 5
            future = calc_future_value(amount, years)
            potential_gain = future - amount
            score = regret_score(amount, potential_gain, years, recurring=False)
            return category, amount, score, insight, future, years

        # no numeric found
        category = 'Unknown'
        amount = 0
        score = 0
        insight = "Could not parse numeric value; please provide a clearer purchase statement."
        future = 0
        years = 0
        return category, amount, score, insight, future, years

    @team3_bp.route('/', methods=['GET'])
    def index():
        return render_template('team3/index.html')

    @team3_bp.route('/result', methods=['POST'])
    def result():
        decision = request.form.get('decision', '')
        if not decision:
            return redirect(url_for('team3.index'))

        category, amount, score, insight, future, years = parse_decision(decision)
        entry = RegretEntry(
            decision_text=decision,
            category=category,
            score=score,
            insight=insight,
            amount=amount
        )
        db.session.add(entry)
        db.session.commit()

        amount = round(amount, 2)
        future = round(future, 2)
        saved = round(future - amount, 2)
        value_factor = round(future / amount, 2) if amount > 0 else 1.0
        castle_goal = 5000000
        years_to_castle = calc_years_to_goal(amount, castle_goal)
        unknown_meta = CATEGORY_META.get('Unknown', {}) if CATEGORY_META else {}
        category_meta = CATEGORY_META.get(category, unknown_meta) if CATEGORY_META else unknown_meta
        return render_template(
            'team3/result.html',
            decision=decision,
            category=category,
            amount=amount,
            years=years,
            score=score,
            insight=insight,
            future=future,
            saved=saved,
            value_factor=value_factor,
            range_label=score_label(score),
            category_meta=category_meta,
            castle_goal=castle_goal,
            years_to_castle=years_to_castle,
        )

    @team3_bp.route('/history', methods=['GET'])
    def history():
        entries = RegretEntry.query.order_by(RegretEntry.created_at.desc()).limit(50).all()
        chart_labels = [e.created_at.strftime('%H:%M') for e in entries][::-1]
        chart_scores = [e.score for e in entries][::-1]
        chart_categories = [e.category for e in entries][::-1]
        total_regret = sum(e.amount for e in entries)
        castle_goal = 5000000
        years_to_castle = calc_years_to_goal(total_regret, castle_goal)
        return render_template(
            'team3/history.html',
            entries=entries,
            chart_labels=chart_labels,
            chart_scores=chart_scores,
            chart_categories=chart_categories,
            total_regret=total_regret,
            castle_goal=castle_goal,
            years_to_castle=years_to_castle,
        )

    return team3_bp
