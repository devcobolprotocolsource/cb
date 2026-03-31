async function load() {
  try {
    const res = await fetch('/data/signal.json', {cache: 'no-store'});
    const data = await res.json();
    const root = document.getElementById('content');
    root.innerHTML = '';
    const keys = Object.keys(data).filter(k => k !== 'market_context' && k !== 'last_update');

    const market = data.market_context || {};
    document.getElementById('market').innerHTML = `<div class="card"><strong>Market Context</strong>: ${market.market_type || 'N/A'}, Volatility=${market.volatility || 'N/A'}, Liquidity=${market.liquidity || 'N/A'}</div>`;
    document.getElementById('last').innerText = 'Last update: ' + (data.last_update || new Date().toISOString());

    keys.forEach(symbol => {
      const card = document.createElement('div');
      card.className = 'card';
      const h = document.createElement('h3');
      h.innerText = symbol;
      card.appendChild(h);
      const tfs = data[symbol];
      Object.keys(tfs).forEach(tf => {
        const item = document.createElement('div');
        item.className = 'row';
        const left = document.createElement('div');
        left.innerHTML = `<strong>${tf}</strong>`;
        const right = document.createElement('div');
        const dir = tfs[tf].direction || 'NO TRADE';
        const prob = tfs[tf].probability || 0;
        const conf = tfs[tf].confidence || 'LOW';
        const span = document.createElement('span');
        span.className = 'dir ' + dir.replace(' ', '\\ ');
        span.innerText = dir;
        right.appendChild(span);
        const p = document.createElement('span');
        p.className = 'prob';
        p.style.marginLeft = '10px';
        p.innerText = `${prob}% (${conf})`;
        right.appendChild(p);
        item.appendChild(left);
        item.appendChild(right);
        card.appendChild(item);
      });
      root.appendChild(card);
    });
  } catch (e) {
    document.getElementById('content').innerText = 'Gagal memuat data.';
  }
}

load();
setInterval(load, 60 * 1000);
