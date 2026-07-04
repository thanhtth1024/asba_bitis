#!/usr/bin/env python3
"""
Quick launcher for ABSA Streamlit Dashboard
Runs the interactive dashboard on local machine
"""

import subprocess
import sys
import os
from pathlib import Path

def run_dashboard():
    """Run Streamlit dashboard"""
    
    dashboard_path = Path(__file__).parent / "dashboard.py"
    
    if not dashboard_path.exists():
        print(f"❌ Error: dashboard.py not found at {dashboard_path}")
        sys.exit(1)
    
    print("""
    ╔════════════════════════════════════════════════════════════╗
    ║         🚀 STARTING ABSA DASHBOARD                        ║
    ╚════════════════════════════════════════════════════════════╝
    
    ✓ Opening interactive dashboard...
    ✓ Dashboard will open in your default browser
    ✓ Press Ctrl+C to stop the server
    
    Dashboard available at: http://localhost:8501
    
    """)
    
    # Run streamlit
    try:
        subprocess.run(
            [sys.executable, "-m", "streamlit", "run", str(dashboard_path), "--logger.level=error"],
            cwd=str(Path(__file__).parent)
        )
    except KeyboardInterrupt:
        print("\n\n✓ Dashboard stopped")
        sys.exit(0)
    except Exception as e:
        print(f"❌ Error running dashboard: {e}")
        sys.exit(1)

if __name__ == "__main__":
    run_dashboard()
