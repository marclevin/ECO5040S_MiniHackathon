"""
Team6: Global Purchasing Power Regret - Database Models
"""
from datetime import datetime


def create_team6_models(db):
    """Factory function to create Team6 models."""
    
    class Decision(db.Model):
        __tablename__ = "team6_decision"
        __bind_key__ = 'team6'
        id = db.Column(db.Integer, primary_key=True)
        user_input = db.Column(db.String(200), nullable=False)
        regret_score = db.Column(db.Float, nullable=False)
        insight = db.Column(db.String(300), nullable=False)
        timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    
    return Decision
