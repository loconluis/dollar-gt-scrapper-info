# Import the main app from the root directory
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from main import app

# Vercel serverless function handler
def handler(request):
    return app(request)