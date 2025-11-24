"""
Script pour exécuter tous les tests et générer un rapport HTML
Usage: python generate_test_report.py
"""
import subprocess
import json
import os
from pathlib import Path
from datetime import datetime


def run_tests_with_json_report():
    """Execute pytest with JSON report"""
    print("🧪 Running all tests with JSON report generation...")
    
    # Install pytest-json-report if needed
    try:
        import pytest_jsonreport
    except ImportError:
        print("Installing pytest-json-report...")
        subprocess.run(["pip", "install", "pytest-json-report"], check=True)
    
    # Run tests
    result = subprocess.run([
        "python", "-m", "pytest",
        "tests/",
        "-v",
        "--json-report",
        "--json-report-file=test_report.json",
        "--json-report-indent=2"
    ], capture_output=True, text=True)
    
    print(result.stdout)
    
    return result.returncode == 0


def generate_html_report():
    """Generate HTML report from JSON"""
    print("📊 Generating HTML report...")
    
    if not Path("test_report.json").exists():
        print("❌ test_report.json not found. Run tests first.")
        return
    
    with open("test_report.json", "r", encoding="utf-8") as f:
        data = json.load(f)
    
    # Extract data
    summary = data.get("summary", {})
    tests = data.get("tests", [])
    
    total = summary.get("total", 0)
    passed = summary.get("passed", 0)
    failed = summary.get("failed", 0)
    skipped = summary.get("skipped", 0)
    duration = summary.get("duration", 0)
    
    success_rate = (passed / total * 100) if total > 0 else 0
    
    # Generate HTML
    html = f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Phase 7 - Test Report</title>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}
        
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            padding: 20px;
            min-height: 100vh;
        }}
        
        .container {{
            max-width: 1200px;
            margin: 0 auto;
            background: white;
            border-radius: 12px;
            box-shadow: 0 10px 40px rgba(0,0,0,0.2);
            overflow: hidden;
        }}
        
        .header {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 40px;
            text-align: center;
        }}
        
        .header h1 {{
            font-size: 36px;
            margin-bottom: 10px;
        }}
        
        .header p {{
            font-size: 16px;
            opacity: 0.9;
        }}
        
        .stats {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            padding: 40px;
            background: #f8f9fa;
        }}
        
        .stat-card {{
            background: white;
            padding: 24px;
            border-radius: 8px;
            box-shadow: 0 2px 8px rgba(0,0,0,0.1);
            text-align: center;
            transition: transform 0.2s;
        }}
        
        .stat-card:hover {{
            transform: translateY(-4px);
            box-shadow: 0 4px 12px rgba(0,0,0,0.15);
        }}
        
        .stat-value {{
            font-size: 48px;
            font-weight: bold;
            margin-bottom: 8px;
        }}
        
        .stat-label {{
            font-size: 14px;
            color: #6c757d;
            text-transform: uppercase;
            letter-spacing: 1px;
        }}
        
        .stat-card.passed .stat-value {{ color: #28a745; }}
        .stat-card.failed .stat-value {{ color: #dc3545; }}
        .stat-card.skipped .stat-value {{ color: #ffc107; }}
        .stat-card.total .stat-value {{ color: #667eea; }}
        
        .progress-bar {{
            margin: 40px;
            height: 40px;
            background: #e9ecef;
            border-radius: 20px;
            overflow: hidden;
            position: relative;
        }}
        
        .progress-fill {{
            height: 100%;
            background: linear-gradient(90deg, #28a745, #20c997);
            transition: width 1s ease;
            display: flex;
            align-items: center;
            justify-content: center;
            color: white;
            font-weight: bold;
            font-size: 18px;
        }}
        
        .tests-section {{
            padding: 40px;
        }}
        
        .section-title {{
            font-size: 24px;
            margin-bottom: 20px;
            padding-bottom: 10px;
            border-bottom: 2px solid #667eea;
        }}
        
        .test-item {{
            background: white;
            border: 1px solid #dee2e6;
            border-radius: 8px;
            padding: 20px;
            margin-bottom: 12px;
            transition: all 0.2s;
        }}
        
        .test-item:hover {{
            box-shadow: 0 4px 12px rgba(0,0,0,0.1);
        }}
        
        .test-item.passed {{
            border-left: 4px solid #28a745;
        }}
        
        .test-item.failed {{
            border-left: 4px solid #dc3545;
            background: #fff5f5;
        }}
        
        .test-item.skipped {{
            border-left: 4px solid #ffc107;
        }}
        
        .test-header {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 8px;
        }}
        
        .test-name {{
            font-weight: 600;
            font-size: 16px;
        }}
        
        .test-status {{
            padding: 4px 12px;
            border-radius: 12px;
            font-size: 12px;
            font-weight: bold;
            text-transform: uppercase;
        }}
        
        .test-status.passed {{
            background: #d4edda;
            color: #155724;
        }}
        
        .test-status.failed {{
            background: #f8d7da;
            color: #721c24;
        }}
        
        .test-status.skipped {{
            background: #fff3cd;
            color: #856404;
        }}
        
        .test-details {{
            font-size: 14px;
            color: #6c757d;
            margin-top: 8px;
        }}
        
        .test-duration {{
            font-size: 12px;
            color: #adb5bd;
        }}
        
        .error-message {{
            background: #f8d7da;
            border: 1px solid #f5c6cb;
            border-radius: 4px;
            padding: 12px;
            margin-top: 12px;
            font-family: 'Courier New', monospace;
            font-size: 13px;
            color: #721c24;
            white-space: pre-wrap;
            word-wrap: break-word;
        }}
        
        .footer {{
            text-align: center;
            padding: 20px;
            background: #f8f9fa;
            color: #6c757d;
            font-size: 14px;
        }}
        
        @media (max-width: 768px) {{
            .stats {{
                grid-template-columns: 1fr 1fr;
            }}
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🧪 Phase 7 - Test Report</h1>
            <p>YouTube Sentiment Analysis System - Tests et Validation</p>
            <p style="margin-top: 10px; font-size: 14px;">Generated on {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}</p>
        </div>
        
        <div class="stats">
            <div class="stat-card total">
                <div class="stat-value">{total}</div>
                <div class="stat-label">Total Tests</div>
            </div>
            <div class="stat-card passed">
                <div class="stat-value">{passed}</div>
                <div class="stat-label">Passed</div>
            </div>
            <div class="stat-card failed">
                <div class="stat-value">{failed}</div>
                <div class="stat-label">Failed</div>
            </div>
            <div class="stat-card skipped">
                <div class="stat-value">{skipped}</div>
                <div class="stat-label">Skipped</div>
            </div>
        </div>
        
        <div class="progress-bar">
            <div class="progress-fill" style="width: {success_rate}%">
                {success_rate:.1f}% Success Rate
            </div>
        </div>
        
        <div class="tests-section">
            <h2 class="section-title">📋 Test Results ({duration:.2f}s total)</h2>
"""
    
    # Group tests by file
    tests_by_file = {}
    for test in tests:
        nodeid = test.get("nodeid", "")
        file = nodeid.split("::")[0] if "::" in nodeid else "unknown"
        
        if file not in tests_by_file:
            tests_by_file[file] = []
        tests_by_file[file].append(test)
    
    # Add test items
    for file, file_tests in tests_by_file.items():
        html += f'<h3 style="margin-top: 30px; color: #495057;">📄 {file}</h3>'
        
        for test in file_tests:
            outcome = test.get("outcome", "unknown")
            name = test.get("nodeid", "Unknown Test").split("::")[-1]
            duration = test.get("duration", 0)
            
            html += f"""
            <div class="test-item {outcome}">
                <div class="test-header">
                    <div class="test-name">{name}</div>
                    <span class="test-status {outcome}">{outcome}</span>
                </div>
                <div class="test-duration">⏱️ {duration:.3f}s</div>
"""
            
            # Add error message if failed
            if outcome == "failed":
                call = test.get("call", {})
                longrepr = call.get("longrepr", "No error details available")
                html += f'<div class="error-message">{longrepr}</div>'
            
            html += "</div>"
    
    html += """
        </div>
        
        <div class="footer">
            <p>ENSAM Rabat - INDIA - Cloud Computing & Virtualization</p>
            <p>Phase 7: Tests et Validation - Prof. Maria Zemzami</p>
        </div>
    </div>
</body>
</html>
"""
    
    # Write HTML
    with open("test_report.html", "w", encoding="utf-8") as f:
        f.write(html)
    
    print(f"✅ HTML report generated: test_report.html")
    print(f"   Total: {total} | Passed: {passed} | Failed: {failed} | Success: {success_rate:.1f}%")


if __name__ == "__main__":
    print("=" * 50)
    print("  PHASE 7 - TEST REPORT GENERATOR")
    print("=" * 50)
    print()
    
    # Run tests
    success = run_tests_with_json_report()
    
    # Generate report
    generate_html_report()
    
    print()
    print("=" * 50)
    print("✅ Report generation complete!")
    print("   Open test_report.html in your browser")
    print("=" * 50)
