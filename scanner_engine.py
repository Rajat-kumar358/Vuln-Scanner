import requests, re, os, joblib, numpy as np, urllib.parse
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.ensemble import RandomForestClassifier
from concurrent.futures import ThreadPoolExecutor

class CyberVulnScanner:
    def __init__(self, target):
        self.target = target
        self.results = []
        self.risk_score = 0
        self._init_ml()
    
    def _init_ml(self):
        os.makedirs('models', exist_ok=True)
        if not os.path.exists('models/xss_model.pkl'):
            xss = ["<script>alert(1)</script>"]*20 + ["login"]*40
            y = [1]*20 + [0]*40
            vec = TfidfVectorizer()
            model = RandomForestClassifier(n_estimators=50)
            model.fit(vec.fit_transform(xss), y)
            joblib.dump(model, 'models/xss_model.pkl')
            joblib.dump(vec, 'models/xss_vec.pkl')
    
    def scan(self):
        self.results = []
        urls = [self.target, self.target+'login', self.target+'admin']
        
        def check_url(url):
            try:
                r = requests.get(url, timeout=5)
                content = r.text.lower()
                
                # SQLi
                if any(e in content for e in ['sql', 'mysql', 'ora']):
                    self.results.append({'type':'SQL Injection', 'level':'critical', 'url':url})
                
                # XSS ML
                scripts = re.findall(r'<script.*?</script>', r.text, re.I)
                for s in scripts[:2]:
                    vec = joblib.load('models/xss_vec.pkl')
                    model = joblib.load('models/xss_model.pkl')
                    prob = model.predict_proba(vec.transform([s]))[0][1]
                    if prob > 0.3:
                        self.results.append({
                            'type':f'AI XSS ({prob:.0%})', 
                            'level':'high' if prob>0.6 else 'medium',
                            'url':url
                        })
                        
                # Emails
                emails = len(re.findall(r'[\w\.-]+@[\w\.-]+', r.text))
                if emails > 0:
                    self.results.append({'type':f'Email Leak ({emails})', 'level':'high', 'url':url})
                    
            except: pass
        
        with ThreadPoolExecutor(4) as exe:
            exe.map(check_url, urls)
        
        self.risk_score = min(len(self.results)*2, 10)
        return self.results
