"""
Team4: Crypto Investment Regret - Blueprint
"""
import json
from flask import Blueprint, render_template, request, redirect, url_for
from datetime import datetime


def create_team4_blueprint(app):
    """Create and configure Team4 blueprint."""
    
    from models import db, Team4RegretRecord as RegretRecord
    
    import sys
    import os
    team4_path = os.path.dirname(os.path.abspath(__file__))
    if team4_path not in sys.path:
        sys.path.insert(0, team4_path)
    
    from services.api_client import CryptoCompareClient
    from utils import parse_amount_frequency, compute_future_value, compute_regret_score, generate_chart_data
    
    team4_bp = Blueprint('team4', __name__, template_folder='templates', static_folder='static')
    
    crypto_client = CryptoCompareClient()
    
    @team4_bp.app_template_filter('currency')
    def currency_filter(value):
        return f"R{value:,.0f}"

    @team4_bp.route('/', methods=['GET', 'POST'])
    def index():
        if request.method == 'POST':
            decision = request.form.get('decision', '').strip()
            amount_raw = request.form.get('amount', '').strip()
            frequency = request.form.get('frequency', 'one-time')
            years = float(request.form.get('years', 1))
            crypto_symbol = request.form.get('crypto_symbol', 'BTC').upper()

            amount, parsed_freq = parse_amount_frequency(amount_raw or decision, frequency)
            frequency = parsed_freq
            if amount <= 0:
                return render_template('team4/index.html', error='Enter a valid numeric amount')

            cagr = crypto_client.fetch_annual_crypto_cagr(crypto_symbol) or 0.20
            spent_total = compute_future_value(amount, frequency, years, contributions=False)
            invested_value = compute_future_value(amount, frequency, years, rate=cagr, contributions=True)
            regret_score = compute_regret_score(spent_total, invested_value, frequency, cagr)

            record = RegretRecord(
                raw_text=decision or f'{amount} {frequency}',
                amount=amount,
                frequency=frequency,
                years=years,
                crypto_symbol=crypto_symbol,
                spent_total=spent_total,
                invested_value=invested_value,
                regret_score=regret_score,
            )
            db.session.add(record)
            db.session.commit()
            return redirect(url_for('team4.result', record_id=record.id))

        return render_template('team4/index.html')

    @team4_bp.route('/result')
    def result():
        record_id = request.args.get('record_id', type=int)
        record = RegretRecord.query.get(record_id)
        if not record:
            return redirect(url_for('team4.index'))

        totals = db.session.query(
            db.func.sum(RegretRecord.spent_total),
            db.func.sum(RegretRecord.invested_value)
        ).first()
        total_spent = totals[0] or 0
        total_invested = totals[1] or 0
        total_opportunity_cost = total_invested - total_spent

        if record.regret_score <= 20:
            category = 'Probably fine'
        elif record.regret_score <= 50:
            category = 'Mild regret'
        elif record.regret_score <= 80:
            category = 'Risky decision'
        else:
            category = 'High regret'

        cagr_val = round(crypto_client.fetch_annual_crypto_cagr(record.crypto_symbol) or 0.20, 4)
        n_years = max(1, int(record.years))
        chart_labels, chart_spent_data, chart_invested_data = generate_chart_data(
            record.amount, record.frequency, n_years, cagr_val
        )

        multiplier = record.invested_value / record.spent_total if record.spent_total > 0 else 1
        breakdown = {
            'growth_gap':  round(min(60, max(0, (multiplier - 1) * 30))),
            'habit_tax':   {'daily': 25, 'weekly': 15, 'monthly': 10, 'one-time': 0}.get(record.frequency, 0),
            'crypto_heat': round(min(15, abs(cagr_val) * 50)),
        }

        chart_data = json.dumps({
            'labels': chart_labels,
            'spent': chart_spent_data,
            'invested': chart_invested_data,
            'regret_score': record.regret_score,
            'spent_total': round(record.spent_total, 2),
            'invested_value': round(record.invested_value, 2),
            'opportunity_cost': round(max(0, record.invested_value - record.spent_total), 2),
        })

        return render_template('team4/result.html', record=record, total_spent=total_spent,
                               total_invested=total_invested,
                               total_opportunity_cost=total_opportunity_cost,
                               category=category,
                               cagr=cagr_val,
                               breakdown=breakdown,
                               chart_data=chart_data)

    return team4_bp
