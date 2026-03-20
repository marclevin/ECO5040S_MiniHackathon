"""
All database models for all 6 teams.
Each model is bound to its own database via __bind_key__.
"""
from datetime import datetime
from flask_sqlalchemy import SQLAlchemy

# This will be initialized from main_app
db = SQLAlchemy()


# ============================================================================
# TEAM 1: Inflation Regret Calculator
# ============================================================================
class Team1Calculation(db.Model):
    __tablename__ = 'team1_calculation'
    __bind_key__ = 'team1'
    
    id = db.Column(db.Integer, primary_key=True)
    description = db.Column(db.Text, nullable=False)
    initial_amount = db.Column(db.Float, nullable=False)
    start_year = db.Column(db.Integer, nullable=False)
    end_year = db.Column(db.Integer, nullable=False)
    inflation_rate = db.Column(db.Float, nullable=False)
    inflation_source = db.Column(db.String(50), nullable=False)
    future_cost = db.Column(db.Float, nullable=False)
    purchasing_power_loss = db.Column(db.Float, nullable=False)
    regret_score = db.Column(db.Float, nullable=False)
    verdict = db.Column(db.String(30), nullable=False)
    insight = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)


# ============================================================================
# TEAM 2: Multi-Category Regret Simulator
# ============================================================================
class Team2RegretEntry(db.Model):
    __tablename__ = "team2_regret_entry"
    __bind_key__ = 'team2'
    
    id = db.Column(db.Integer, primary_key=True)
    description = db.Column(db.String(512), nullable=False)
    amount = db.Column(db.Float, nullable=False)
    currency = db.Column(db.String(8), nullable=False)
    frequency = db.Column(db.String(32), nullable=False)
    category = db.Column(db.String(32), nullable=False)
    sub_category = db.Column(db.String(64), nullable=False)
    sub_sub_category = db.Column(db.String(128), nullable=True)
    years = db.Column(db.Float, nullable=False, default=1.0)
    habit_gravity_score = db.Column(db.Float, nullable=True)
    rand_betrayal_score = db.Column(db.Float, nullable=True)
    inflation_creep_score = db.Column(db.Float, nullable=True)
    opportunity_ghost_score = db.Column(db.Float, nullable=True)
    time_thief_score = db.Column(db.Float, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class Team2SectorReturn(db.Model):
    __tablename__ = "team2_sector_return"
    __bind_key__ = 'team2'
    
    id = db.Column(db.Integer, primary_key=True)
    sector_name = db.Column(db.String(128), unique=True, nullable=False)
    annual_return_pct = db.Column(db.Float, nullable=False)
    example_stock = db.Column(db.String(128), nullable=True)
    keywords = db.Column(db.String(512), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


# ============================================================================
# TEAM 3: Time Regret Calculator
# ============================================================================
class Team3RegretEntry(db.Model):
    __tablename__ = "team3_regret_entry"
    __bind_key__ = 'team3'
    
    id = db.Column(db.Integer, primary_key=True)
    decision_text = db.Column(db.String(500), nullable=False)
    category = db.Column(db.String(100), nullable=False)
    score = db.Column(db.Float, nullable=False)
    insight = db.Column(db.Text, nullable=False)
    amount = db.Column(db.Float, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


# ============================================================================
# TEAM 4: Crypto Investment Regret
# ============================================================================
class Team4RegretRecord(db.Model):
    __tablename__ = "team4_regret_record"
    __bind_key__ = 'team4'
    
    id = db.Column(db.Integer, primary_key=True)
    raw_text = db.Column(db.String(512))
    amount = db.Column(db.Float)
    frequency = db.Column(db.String(32))
    years = db.Column(db.Float)
    crypto_symbol = db.Column(db.String(16))
    spent_total = db.Column(db.Float)
    invested_value = db.Column(db.Float)
    regret_score = db.Column(db.Integer)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


# ============================================================================
# TEAM 5: Takeout vs Cooking
# ============================================================================
class Team5UserInput(db.Model):
    __tablename__ = 'team5_user_inputs'
    __bind_key__ = 'team5'
    
    id = db.Column(db.Integer, primary_key=True)
    price = db.Column(db.Float, nullable=False)
    category = db.Column(db.String(50), nullable=False)
    delivery_option = db.Column(db.String(20), nullable=False)
    home_price = db.Column(db.Float, nullable=False)
    delivery_fee = db.Column(db.Float, nullable=False)
    difference_saved = db.Column(db.Float, nullable=False)
    commodity_growth = db.Column(db.Float, nullable=False)
    regret_score = db.Column(db.Float, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class Team5CommodityData(db.Model):
    __tablename__ = 'team5_commodity_data'
    __bind_key__ = 'team5'
    
    id = db.Column(db.Integer, primary_key=True)
    symbol = db.Column(db.String(10), nullable=False)
    date = db.Column(db.String(10), nullable=False)
    open_price = db.Column(db.Float, nullable=False)
    close_price = db.Column(db.Float, nullable=False)
    high_price = db.Column(db.Float, nullable=False)
    low_price = db.Column(db.Float, nullable=False)
    volume = db.Column(db.Float, nullable=True)
    fetched_at = db.Column(db.DateTime, default=datetime.utcnow)


# ============================================================================
# TEAM 6: Global Purchasing Power
# ============================================================================
class Team6Decision(db.Model):
    __tablename__ = "team6_decision"
    __bind_key__ = 'team6'
    
    id = db.Column(db.Integer, primary_key=True)
    user_input = db.Column(db.String(200), nullable=False)
    regret_score = db.Column(db.Float, nullable=False)
    insight = db.Column(db.String(300), nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
