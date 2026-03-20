"""
Centralized configuration for all team applications.
Each team has its own database and metadata.
"""
import os

# Get the base directory
BASE_DIR = os.path.abspath(os.path.dirname(__file__))
INSTANCE_DIR = os.path.join(BASE_DIR, 'instance')

# Ensure instance directory exists
os.makedirs(INSTANCE_DIR, exist_ok=True)

class Config:
    """Base configuration."""
    SECRET_KEY = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Default database URI (required by Flask-SQLAlchemy)
    SQLALCHEMY_DATABASE_URI = f'sqlite:///{os.path.join(INSTANCE_DIR, "default.db")}'
    
    # Database binds for each team
    SQLALCHEMY_BINDS = {
        'team1': f'sqlite:///{os.path.join(INSTANCE_DIR, "team1.db")}',
        'team2': f'sqlite:///{os.path.join(INSTANCE_DIR, "team2.db")}',
        'team3': f'sqlite:///{os.path.join(INSTANCE_DIR, "team3.db")}',
        'team4': f'sqlite:///{os.path.join(INSTANCE_DIR, "team4.db")}',
        'team5': f'sqlite:///{os.path.join(INSTANCE_DIR, "team5.db")}',
        'team6': f'sqlite:///{os.path.join(INSTANCE_DIR, "team6.db")}',
    }
    
    # Team metadata and configurations
    TEAMS = {
        'team1': {
            'name': 'Team 1: Inflation Regret Calculator',
            'description': 'Calculate the regret of spending vs inflation over time',
            'db_uri': f'sqlite:///{os.path.join(INSTANCE_DIR, "team1.db")}',
            'color': '#FF6B6B',
            'icon': '📈',
            'members': ['Sian', 'Muki']
        },
        'team2': {
            'name': 'Team 2: Multi-Category Regret Simulator',
            'description': 'Multi-dimensional regret scoring across categories',
            'db_uri': f'sqlite:///{os.path.join(INSTANCE_DIR, "team2.db")}',
            'color': '#4ECDC4',
            'icon': '🎯',
            'members': ['Kerry-Lynn', 'Joseph', 'Maesela']
        },
        'team3': {
            'name': 'Team 3: Disney-Style Time Regret Calculator',
            'description': 'Parse free-form text to calculate time-based regrets',
            'db_uri': f'sqlite:///{os.path.join(INSTANCE_DIR, "team3.db")}',
            'color': '#45B7D1',
            'icon': '⏰',
            'members': ['Francesca','Rafaela','Lilitha']
        },
        'team4': {
            'name': 'Team 4: Crypto Investment Regret Meter',
            'description': 'Measure regret on cryptocurrency investment decisions',
            'db_uri': f'sqlite:///{os.path.join(INSTANCE_DIR, "team4.db")}',
            'color': '#F7B801',
            'icon': '₿',
            'members': ['Raibim', 'Claire', 'Ndumiso']
        },
        'team5': {
            'name': 'Team 5: Takeout vs Cooking Regret',
            'description': 'Compare takeout costs vs cooking at home',
            'db_uri': f'sqlite:///{os.path.join(INSTANCE_DIR, "team5.db")}',
            'color': '#95E1D3',
            'icon': '🍕',
            'members': ['Nikola', 'Marco']
        },
        'team6': {
            'name': 'Team 6: Global Purchasing Power Regret',
            'description': 'Measure regret using global purchasing power metrics',
            'db_uri': f'sqlite:///{os.path.join(INSTANCE_DIR, "team6.db")}',
            'color': '#A8E6CF',
            'icon': '🌍',
            'members': ['Mridula', 'Realeboha']
        }
    }

class DevelopmentConfig(Config):
    """Development configuration."""
    DEBUG = True

class ProductionConfig(Config):
    """Production configuration."""
    DEBUG = False

config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}
