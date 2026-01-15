// Matrix animation
const canvas = document.getElementById('matrix'),
    ctx = canvas.getContext('2d');
canvas.width = window.innerWidth;
canvas.height = window.innerHeight;
const chars = '01アイウエオカキクケコ',
    font = 14,
    cols = canvas.width / font,
    drops = Array(cols).fill(1);
setInterval(() => {
    ctx.fillStyle = 'rgba(0,0,0,0.05)';
    ctx.fillRect(0, 0, canvas.width, canvas.height);
    ctx.fillStyle = '#0f0';
    ctx.font = `${font}px monospace`;
    for (let i = 0; i < drops.length; i++) {
        const text = chars[Math.floor(Math.random() * chars.length)];
        ctx.fillText(text, i * font, drops[i] * font);
        drops[i]++;
        if (drops[i] * font > canvas.height && Math.random() > 0.97) drops[i] = 0;
    }
}, 50);

// Scan function
async function scan() {
    const url = document.getElementById('url').value;
    if (!url.startsWith('http')) { alert('Enter valid URL'); return; }

    document.getElementById('status').innerHTML = '🔍 Scanning...';
    document.getElementById('status').className = 'status scanning';
    document.getElementById('results').innerHTML = '';

    try {
        const res = await fetch('/scan', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ target: url })
        });
        const data = await res.json();

        document.getElementById('risk').textContent = data.risk_score;
        document.getElementById('count').textContent = data.vulns;
        document.getElementById('status').innerHTML = `✅ Complete! Risk: ${data.risk_score}/10`;
        document.getElementById('status').className = 'status ready';

        document.getElementById('results').innerHTML = data.results.map((v, i) => `
            <div class="vuln ${v.level}" style="animation-delay:${i*.1}s">
                <h3>${v.type}</h3>
                <p>${v.url||data.target}</p>
            </div>
        `).join('');
    } catch (e) {
        document.getElementById('status').innerHTML = '❌ Error: ' + e.message;
    }
}