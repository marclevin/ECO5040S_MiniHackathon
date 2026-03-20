"""
Team1: Inflation Regret Calculator - Database Models
"""
from datetime import datetime


# These model classes will be registered with the main app's db instance
class Calculation:
    """Calculation model will be created as db.Model when registered with main_app"""
    
    __tablename__ = 'team1_calculation'
    __bind_key__ = 'team1'
    
    id = None  # Will be db.Column(db.Integer, primary_key=True)
    description = None
    initial_amount = None
    start_year = None
    end_year = None
    inflation_rate = None
    inflation_source = None
    future_cost = None
    purchasing_power_loss = None
    regret_score = None
    verdict = None
    insight = None
    created_at = None
