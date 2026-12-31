const DASH='https://nazfaheem221-ops.github.io/faheem-video-studio/';
document.querySelectorAll('[data-to]').forEach(b=>b.onclick=()=>{const p=document.getElementById('p').value.trim();
  chrome.tabs.create({url:DASH+(p?'?to='+b.dataset.to+'&prompt='+encodeURIComponent(p):'#'+b.dataset.to)});});
