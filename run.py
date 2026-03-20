"""
Entry point for the Regret Meter orchestrated Flask application.
Run this file to start the application:
    python run.py
"""
from main_app import create_app

if __name__ == '__main__':
    app = create_app('development')
    print("\n" + "="*60)
    print("🔍 Regret Meter Dashboard Starting")
    print("="*60)
    print("\nOpen your browser and navigate to:")
    print("  👉 http://localhost:5000/")
    print("\nAvailable teams:")
    print("  🔴 Team 1: /team1/  - Inflation Regret Calculator")
    print("  🔵 Team 2: /team2/  - Multi-Category Regret Simulator")
    print("  🟦 Team 3: /team3/  - Time Regret Calculator")
    print("  🟨 Team 4: /team4/  - Crypto Investment Regret Meter")
    print("  🟩 Team 5: /team5/  - Takeout vs Cooking Regret")
    print("  🟢 Team 6: /team6/  - Global Purchasing Power Regret")
    print("\nPress Ctrl+C to stop")
    print("="*60 + "\n")
    app.run(debug=True, port=5000)
