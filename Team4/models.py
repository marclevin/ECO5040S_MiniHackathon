"""
Team4: Crypto Investment Regret - Database Models
"""
from datetime import datetime


def create_team4_models(db):
    """Factory function to create Team4 models."""
    
    class RegretRecord(db.Model):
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
    
    return RegretRecord
