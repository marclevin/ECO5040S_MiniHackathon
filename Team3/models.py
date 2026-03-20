"""
Team3: Time Regret Calculator - Database Models
"""
from datetime import datetime


def create_team3_models(db):
    """Factory function to create Team3 models."""
    
    class RegretEntry(db.Model):
        __tablename__ = "team3_regret_entry"
        __bind_key__ = 'team3'
        id = db.Column(db.Integer, primary_key=True)
        decision_text = db.Column(db.String(500), nullable=False)
        category = db.Column(db.String(100), nullable=False)
        score = db.Column(db.Float, nullable=False)
        insight = db.Column(db.Text, nullable=False)
        amount = db.Column(db.Float, nullable=False)
        created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    return RegretEntry
