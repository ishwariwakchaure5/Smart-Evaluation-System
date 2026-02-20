#!/bin/bash
# Install all required dependencies for NeuroEval

cd "$(dirname "$0")"

echo "=========================================="
echo "  Installing NeuroEval Dependencies"
echo "=========================================="
echo ""

# Activate virtual environment
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

source venv/bin/activate
echo "✓ Virtual environment activated"
echo ""

# Upgrade pip
echo "Upgrading pip..."
pip install --upgrade pip -q
echo "✓ Pip upgraded"
echo ""

# Install core dependencies first
echo "Installing core dependencies..."
pip install Flask Flask-CORS pymongo numpy python-dotenv Werkzeug requests -q
echo "✓ Core dependencies installed"
echo ""

# Install video processing dependencies
echo "Installing video processing dependencies..."
pip install opencv-python moviepy Pillow -q
echo "✓ Video processing dependencies installed"
echo ""

# Install ML dependencies (optional - may fail on Python 3.13)
echo "Installing ML dependencies (optional)..."
pip install scipy scikit-learn pandas -q 2>/dev/null || echo "⚠ Some ML packages may not be available"
echo ""

# Install report generation
echo "Installing report generation..."
pip install weasyprint matplotlib -q 2>/dev/null || echo "⚠ Report generation may not be available"
echo ""

# Test critical imports
echo "Testing critical imports..."
python3 -c "
try:
    import flask, pymongo, numpy, cv2
    from moviepy.editor import VideoFileClip
    print('✓ All critical dependencies installed successfully!')
except ImportError as e:
    print(f'✗ Missing dependency: {e}')
    exit(1)
"

echo ""
echo "=========================================="
echo "  Installation Complete!"
echo "=========================================="
echo ""
echo "You can now start the backend with:"
echo "  source venv/bin/activate"
echo "  cd backend"
echo "  python3 __init__.py"
echo ""


