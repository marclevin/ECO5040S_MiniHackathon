"""
Team5: Takeout vs Cooking Regret - Blueprint
"""
from flask import Blueprint, render_template, request, jsonify
from datetime import datetime
import os


def create_team5_blueprint(app):
    """Create and configure Team5 blueprint."""
    
    from models import db, Team5UserInput as UserInput, Team5CommodityData as CommodityData

    import sys
    team5_path = os.path.dirname(os.path.abspath(__file__))
    if team5_path not in sys.path:
        sys.path.insert(0, team5_path)
    
    from api_handler import fetch_commodity_data
    from calculations import (
        calculate_regret_score,
        simulate_investment,
        calculate_commodity_growth,
    )
    
    team5_bp = Blueprint('team5', __name__, template_folder='templates', static_folder='static')
    
    def load_categories():
        """Load food categories from CSV file."""
        categories = []
        csv_path = os.path.join(team5_path, 'categories.csv')
        
        if not os.path.exists(csv_path):
            return []
        
        with open(csv_path, 'r') as f:
            lines = f.readlines()[1:]
            for line in lines:
                parts = line.strip().split(',')
                if len(parts) >= 2:
                    categories.append({
                        'name': parts[0].strip(),
                        'home_price': float(parts[1].strip())
                    })
        
        return categories

    def get_home_price(category):
        """Get home-cooked price for a category."""
        for cat in load_categories():
            if cat['name'].lower() == category.lower():
                return cat['home_price']
        raise ValueError(f'Category {category} not found')

    @team5_bp.route('/', methods=['GET'])
    def home():
        """Home page - input form for takeout meal."""
        try:
            categories = load_categories()
            return render_template('team5/home.html', categories=categories)
        except Exception as e:
            return jsonify({'error': f'Error loading categories: {str(e)}'}), 500

    @team5_bp.route('/result', methods=['POST'])
    def result():
        """Result page - display regret score and commodity price graph."""
        try:
            data = request.get_json()
            
            if not all(key in data for key in ['price', 'category', 'delivery_option']):
                return jsonify({'error': 'Missing required fields'}), 400
            
            takeout_price = float(data['price'])
            category = data['category']
            delivery_option = data['delivery_option']
            
            commodity_data = fetch_commodity_data()
            home_price = get_home_price(category)
            delivery_fee = 50 if delivery_option.lower() == 'delivery' else 0
            difference_saved = takeout_price - home_price - delivery_fee
            
            investment_data = simulate_investment(difference_saved, commodity_data)
            commodity_growth = calculate_commodity_growth(investment_data) if investment_data else 0

            regret_score = calculate_regret_score(
                difference_saved=difference_saved,
                takeout_price=takeout_price,
                commodity_growth=commodity_growth
            )

            user_input = UserInput(
                price=takeout_price,
                category=category,
                delivery_option=delivery_option,
                home_price=home_price,
                delivery_fee=delivery_fee,
                difference_saved=difference_saved,
                commodity_growth=commodity_growth,
                regret_score=regret_score,
                created_at=datetime.utcnow()
            )
            db.session.add(user_input)
            db.session.commit()

            graph_data = investment_data

            return jsonify({
                'regret_score': regret_score,
                'difference_saved': difference_saved,
                'commodity_growth': commodity_growth,
                'graph_data': graph_data,
                'category': category,
                'takeout_price': takeout_price,
                'home_price': home_price,
                'delivery_fee': delivery_fee
            })
        
        except ValueError as e:
            return jsonify({'error': f'Invalid input: {str(e)}'}), 400
        except Exception as e:
            return jsonify({'error': f'Error calculating regret score: {str(e)}'}), 500

    return team5_bp
