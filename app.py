"""
Drug Discovery Pipeline - Main Application
============================================

AI-powered drug discovery platform using NVIDIA OpenFold2
for protein structure prediction and drug design.

Usage:
    python app.py

Then open http://localhost:5000 in your browser.
"""

from flask import Flask, render_template, jsonify, send_from_directory
from flask_cors import CORS
from api.routes import api_blueprint
from config import Config
import os

# Initialize Flask app
app = Flask(__name__)
app.config.from_object(Config)
CORS(app)

# Register API blueprint
app.register_blueprint(api_blueprint)


# ==================== WEB ROUTES ====================

@app.route('/')
def index():
    """Main dashboard page."""
    return render_template('index.html')


@app.route('/pipeline')
def pipeline():
    """Pipeline visualization page."""
    return render_template('pipeline.html')


@app.route('/results')
def results():
    """Results display page."""
    return render_template('results.html')


@app.route('/about')
def about():
    """About page with educational content."""
    return render_template('about.html')


@app.route('/test3d')
def test3d():
    """3D viewer test page for debugging."""
    return render_template('test3d.html')


# ==================== STATIC FILES ====================

@app.route('/static/<path:filename>')
def serve_static(filename):
    """Serve static files."""
    return send_from_directory('static', filename)


# ==================== ERROR HANDLERS ====================

@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors."""
    return jsonify({
        "success": False,
        "error": "Resource not found",
        "code": 404
    }), 404


@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors."""
    return jsonify({
        "success": False,
        "error": "Internal server error",
        "code": 500
    }), 500


# ==================== STARTUP ====================

def print_banner():
    """Print startup banner."""
    banner = """
    ╔══════════════════════════════════════════════════════════════╗
    ║                                                              ║
    ║     🧬  DRUG DISCOVERY PIPELINE  🧬                          ║
    ║     ─────────────────────────────                            ║
    ║     Powered by NVIDIA OpenFold2                              ║
    ║                                                              ║
    ║     College Project: AI-Powered Drug Discovery               ║
    ║                                                              ║
    ╠══════════════════════════════════════════════════════════════╣
    ║                                                              ║
    ║     Pipeline Steps:                                          ║
    ║     1. Target Selection     - Choose disease targets         ║
    ║     2. Structure Prediction - Predict 3D protein structure   ║
    ║     3. Binding Site ID      - Find drug binding pockets      ║
    ║     4. Drug Design          - Generate candidate molecules   ║
    ║                                                              ║
    ╠══════════════════════════════════════════════════════════════╣
    ║                                                              ║
    ║     🌐  Dashboard:   http://localhost:8888                   ║
    ║     📡  API Docs:    http://localhost:8888/api/health        ║
    ║                                                              ║
    ╚══════════════════════════════════════════════════════════════╝
    """
    print(banner)


if __name__ == '__main__':
    print_banner()

    # Check for API key
    if not Config.NVIDIA_API_KEY or Config.NVIDIA_API_KEY.startswith("nvapi-"):
        print("    ✓ NVIDIA API Key configured")
    else:
        print("    ⚠ Warning: No NVIDIA API key found. Demo mode will be used.")

    print("\n    Starting server...")
    print("    Press Ctrl+C to stop\n")

    app.run(
        host='0.0.0.0',
        port=8888,
        debug=Config.DEBUG
    )
