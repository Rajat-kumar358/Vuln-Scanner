from flask import Flask, render_template, request, jsonify
import os
from scanner_engine import CyberVulnScanner

app = Flask(__name__)
os.makedirs('models', exist_ok=True)
scans = []

@app.route('/')
def index():
    return render_template('dashboard.html')

@app.route('/scan', methods=['POST'])
def scan():
    target = request.json['target']
    scanner = CyberVulnScanner(target)
    results = scanner.scan()
    
    scan_data = {
        'target': target,
        'risk_score': scanner.risk_score,
        'vulns': len([v for v in results if v['level'] != 'info']),
        'results': results[:12]
    }
    return jsonify(scan_data)

if __name__ == '__main__':
    print("🚀 CyberVuln AI ML Scanner starting...")
    app.run(debug=True, port=5001)
