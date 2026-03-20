"""
Team5: Takeout vs Cooking - Database Models
"""
from datetime import datetime


def create_team5_models(db):
    """Factory function to create Team5 models."""
    
    class UserInput(db.Model):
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

    class CommodityData(db.Model):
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
        db.UniqueConstraint('symbol', 'date', name='unique_symbol_date')
    
    return UserInput, CommodityData
