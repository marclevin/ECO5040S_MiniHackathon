"""
Main Flask application factory.
Orchestrates all 6 team applications as blueprints.
"""
import os
from flask import Flask, render_template
from config import config, INSTANCE_DIR

# Import and initialize database with all models
from models import db, Team1Calculation, Team2RegretEntry, Team2SectorReturn, Team3RegretEntry, Team4RegretRecord, Team5UserInput, Team5CommodityData, Team6Decision


def create_app(config_name='development'):
    """Create and configure the Flask application."""
    app = Flask(__name__, instance_relative_config=True, static_folder='static', static_url_path='/static')
    app.config.from_object(config[config_name])
    
    # Initialize extensions
    db.init_app(app)
    
    # Create instance directory if needed
    os.makedirs(INSTANCE_DIR, exist_ok=True)
    
    with app.app_context():
        # Create database tables for all teams
        db.create_all()
    
    # Register blueprints for each team
    register_blueprints(app)
    
    # Create landing page route
    @app.route('/')
    def index():
        """Landing page with team dashboard."""
        teams = []
        for team_key, team_config in app.config['TEAMS'].items():
            teams.append({
                'key': team_key,
                'name': team_config['name'],
                'description': team_config['description'],
                'color': team_config['color'],
                'icon': team_config['icon'],
                'members': team_config.get('members', []),
                'route': f'/{team_key}/'
            })
        return render_template('index.html', teams=teams)
    
    return app


def register_blueprints(app):
    """Register all team blueprints."""
    from Team1.blueprints import create_team1_blueprint
    from Team2.blueprints import create_team2_blueprint
    from Team3.blueprints import create_team3_blueprint
    from Team4.blueprints import create_team4_blueprint
    from Team5.blueprints import create_team5_blueprint
    from Team6.blueprints import create_team6_blueprint
    
    app.register_blueprint(create_team1_blueprint(app), url_prefix='/team1')
    app.register_blueprint(create_team2_blueprint(app), url_prefix='/team2')
    app.register_blueprint(create_team3_blueprint(app), url_prefix='/team3')
    app.register_blueprint(create_team4_blueprint(app), url_prefix='/team4')
    app.register_blueprint(create_team5_blueprint(app), url_prefix='/team5')
    app.register_blueprint(create_team6_blueprint(app), url_prefix='/team6')
