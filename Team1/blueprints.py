"""
Team1: Inflation Regret Calculator - Blueprint
"""
from flask import Blueprint, jsonify, redirect, render_template, request, url_for
from datetime import datetime
import requests


def create_team1_blueprint(app):
    """Create and configure Team1 blueprint."""
    
    # Import db and models from main app
    from models import db, Team1Calculation as Calculation
    
    # Create blueprint
    team1_bp = Blueprint('team1', __name__, template_folder='templates', static_folder='static')
    
    # Helper functions
    def fetch_average_inflation_rate(start_year, end_year, country_code="ZA"):
        url = f"https://api.worldbank.org/v2/country/{country_code}/indicator/FP.CPI.TOTL.ZG"
        params = {
            "format": "json",
            "per_page": 2000,
            "date": f"{start_year}:{end_year}",
        }
        try:
            response = requests.get(url, params=params, timeout=8)
            response.raise_for_status()
            payload = response.json()
            if not isinstance(payload, list) or len(payload) < 2:
                return None
            rows = payload[1] or []
            values = [row.get("value") for row in rows if row.get("value") is not None]
            if not values:
                return None
            return sum(values) / len(values)
        except (requests.RequestException, ValueError, TypeError):
            return None

    def build_projection(initial_amount, start_year, end_year, inflation_rate):
        if end_year < start_year:
            end_year = start_year
        points = []
        for year in range(start_year, end_year + 1):
            years_elapsed = year - start_year
            projected_cost = initial_amount * ((1 + inflation_rate) ** years_elapsed)
            points.append({"year": year, "value": round(projected_cost, 2)})
        return points

    def calculate_inflation_regret(initial_amount, start_year, end_year, inflation_rate):
        years = max(0, end_year - start_year)
        future_cost = initial_amount * ((1 + inflation_rate) ** years)
        purchasing_power_loss = future_cost - initial_amount
        loss_percent = (purchasing_power_loss / initial_amount) * 100 if initial_amount > 0 else 0
        duration_factor = min(100, years * 3)
        inflation_factor = min(100, (inflation_rate * 100) * 8)
        weighted_loss = 0.6 * loss_percent
        weighted_duration = 0.25 * duration_factor
        weighted_inflation = 0.15 * inflation_factor
        
        if initial_amount <= 0 or future_cost <= initial_amount:
            regret_score = 0
        else:
            regret_score = weighted_loss + weighted_duration + weighted_inflation
        regret_score = max(0, min(100, regret_score))
        nominal_growth_pct = ((future_cost / initial_amount - 1) * 100) if initial_amount > 0 else 0
        insight = (
            f"From {start_year} to {end_year} ({years} years) at {inflation_rate*100:.2f}% inflation, "
            f"your money needs to grow to R{future_cost:,.2f} to keep buying power, "
            f"a {nominal_growth_pct:.2f}% increase."
        )
        if years > 0:
            annualized_loss = (purchasing_power_loss / years) if years else 0
            insight += f" Average purchasing power loss per year: R{annualized_loss:,.2f}."
        if regret_score >= 50:
            insight += (
                f" If this amount earned more than {inflation_rate*100:.2f}% annually, "
                "it could have protected your purchasing power better."
            )
        if regret_score < 20:
            verdict = "Probably fine"
        elif regret_score < 50:
            verdict = "Mild regret"
        elif regret_score < 80:
            verdict = "Risky decision"
        else:
            verdict = "High regret"
        return {
            "years": years,
            "future_cost": future_cost,
            "purchasing_power_loss": purchasing_power_loss,
            "regret_score": regret_score,
            "insight": insight,
            "verdict": verdict,
            "score_breakdown": {
                "loss": {
                    "label": "Value lost over time",
                    "weight": 60,
                    "raw": loss_percent,
                    "contribution": weighted_loss,
                },
                "duration": {
                    "label": "How long inflation had to compound",
                    "weight": 25,
                    "raw": duration_factor,
                    "contribution": weighted_duration,
                },
                "inflation": {
                    "label": "Average inflation intensity",
                    "weight": 15,
                    "raw": inflation_factor,
                    "contribution": weighted_inflation,
                },
            },
        }

    def parse_payload(payload):
        description = (payload.get("description", "") or "").strip()
        try:
            initial_amount = float(str(payload.get("initial_amount", "0")).replace(",", ""))
        except (ValueError, TypeError):
            initial_amount = 0.0
        try:
            start_year = int(payload.get("start_year", datetime.now().year))
        except (ValueError, TypeError):
            start_year = datetime.now().year
        try:
            end_year = int(payload.get("end_year", start_year))
        except (ValueError, TypeError):
            end_year = start_year
        if end_year < start_year:
            end_year = start_year
        if initial_amount < 0:
            initial_amount = 0.0
        return description, initial_amount, start_year, end_year

    def run_calculation(payload):
        description, initial_amount, start_year, end_year = parse_payload(payload)
        api_rate_percent = fetch_average_inflation_rate(start_year, end_year)
        if api_rate_percent is not None:
            inflation_rate = api_rate_percent / 100.0
            inflation_source = "World Bank"
        else:
            inflation_rate = 0.0
            inflation_source = "World Bank unavailable (used 0%)"
        result_data = calculate_inflation_regret(initial_amount, start_year, end_year, inflation_rate)
        record = Calculation(
            description=description or "No description provided",
            initial_amount=initial_amount,
            start_year=start_year,
            end_year=end_year,
            inflation_rate=inflation_rate,
            inflation_source=inflation_source,
            future_cost=result_data["future_cost"],
            purchasing_power_loss=result_data["purchasing_power_loss"],
            regret_score=result_data["regret_score"],
            verdict=result_data["verdict"],
            insight=result_data["insight"],
        )
        db.session.add(record)
        db.session.commit()
        projection = build_projection(initial_amount, start_year, end_year, inflation_rate)
        return {
            "id": record.id,
            "description": record.description,
            "initial_amount": initial_amount,
            "start_year": start_year,
            "end_year": end_year,
            "inflation_rate": inflation_rate,
            "inflation_source": inflation_source,
            "projection": projection,
            **result_data,
        }
    
    # Routes
    @team1_bp.route("/", methods=["GET"])
    def home():
        current_year = datetime.now().year
        return render_template("calculator.html", current_year=current_year)

    @team1_bp.route("/calculate", methods=["POST"])
    def calculate():
        payload = request.get_json(silent=True) if request.is_json else request.form
        data = run_calculation(payload)
        return jsonify({
            "description": data["description"],
            "initial_amount": round(data["initial_amount"], 2),
            "start_year": data["start_year"],
            "end_year": data["end_year"],
            "years": data["years"],
            "inflation_rate": round(data["inflation_rate"] * 100, 2),
            "inflation_source": data["inflation_source"],
            "future_cost": round(data["future_cost"], 2),
            "purchasing_power_loss": round(data["purchasing_power_loss"], 2),
            "regret_score": round(data["regret_score"], 2),
            "insight": data["insight"],
            "verdict": data["verdict"],
            "projection": data["projection"],
            "score_breakdown": {
                "loss": {
                    "label": data["score_breakdown"]["loss"]["label"],
                    "weight": data["score_breakdown"]["loss"]["weight"],
                    "raw": round(data["score_breakdown"]["loss"]["raw"], 2),
                    "contribution": round(data["score_breakdown"]["loss"]["contribution"], 2),
                },
                "duration": {
                    "label": data["score_breakdown"]["duration"]["label"],
                    "weight": data["score_breakdown"]["duration"]["weight"],
                    "raw": round(data["score_breakdown"]["duration"]["raw"], 2),
                    "contribution": round(data["score_breakdown"]["duration"]["contribution"], 2),
                },
                "inflation": {
                    "label": data["score_breakdown"]["inflation"]["label"],
                    "weight": data["score_breakdown"]["inflation"]["weight"],
                    "raw": round(data["score_breakdown"]["inflation"]["raw"], 2),
                    "contribution": round(data["score_breakdown"]["inflation"]["contribution"], 2),
                },
            },
        })

    @team1_bp.route("/result", methods=["POST"])
    def result():
        data = run_calculation(request.form)
        return render_template("calculation_result.html", **data)

    @team1_bp.route("/history", methods=["GET"])
    def history():
        search_term = request.args.get("q", "").strip()
        query = Calculation.query
        if search_term:
            query = query.filter(Calculation.description.ilike(f"%{search_term}%"))
        records = query.order_by(Calculation.created_at.desc()).all()
        return render_template("calculation_history.html", records=records, search_term=search_term)

    @team1_bp.route("/history/<int:record_id>/delete", methods=["POST"])
    def delete_history(record_id):
        record = Calculation.query.get_or_404(record_id)
        db.session.delete(record)
        db.session.commit()
        return redirect(url_for("team1.history", q=request.args.get("q", "")))

    return team1_bp
