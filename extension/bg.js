const DASH='https://nazfaheem221-ops.github.io/faheem-video-studio/';
const T=[['image','🖼 Image banao'],['kids','👦 Kids Episode topic'],['brain','🧠 AI Brain ko hukam'],['chat','💬 Kimi Chat mein poocho'],['wangp','🎬 WanGP (laptop)']];
chrome.runtime.onInstalled.addListener(()=>{
  chrome.contextMenus.create({id:'fvs',title:'Faheem Studio mein bhejo',contexts:['selection']});
  T.forEach(([id,t])=>chrome.contextMenus.create({id:'fvs_'+id,parentId:'fvs',title:t,contexts:['selection']}));
});
chrome.contextMenus.onClicked.addListener(i=>{
  const to=String(i.menuItemId).replace('fvs_','');
  chrome.tabs.create({url:DASH+'?to='+to+'&prompt='+encodeURIComponent((i.selectionText||'').slice(0,1500))});
});
