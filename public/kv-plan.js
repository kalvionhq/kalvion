/* Kalvion build plan parser + renderer, shared by /scope and /plan. */
(function(){
  var KEYS=['Problem','Recommended build','Kalvion solution','How it works','Data and access needed','Integrations','Timeline','Engagement','Success metric','Main risk'];
  function esc(t){return String(t).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
  function parse(text){
    var f={}, cur=null;
    String(text||'').replace(/\*\*/g,'').replace(/^#+\s*/gm,'').split('\n').forEach(function(line){
      var l=line.trim(); if(!l) return;
      var hit=null;
      KEYS.forEach(function(k){ if(!hit && l.toLowerCase().indexOf(k.toLowerCase()+':')===0) hit=k });
      if(hit){ cur=hit; f[hit]=l.slice(hit.length+1).trim(); }
      else if(cur){ f[cur]=(f[cur]?f[cur]+'\n':'')+l; }
    });
    return f;
  }
  function blk(f,k,cls){
    var v=f[k]; if(!v) return '';
    var items=v.split('\n').filter(function(x){return /^(\d+[.)]|[-•])\s*/.test(x.trim())}), body;
    if(items.length>1) body='<ol>'+items.map(function(x){return '<li>'+esc(x.trim().replace(/^(\d+[.)]|[-•])\s*/,''))+'</li>'}).join('')+'</ol>';
    else body='<p>'+esc(v).replace(/\n/g,'<br>')+'</p>';
    return '<div class="blk'+(cls?' '+cls:'')+'"><span class="label">'+k+'</span>'+body+'</div>';
  }
  function render(text){
    var f=parse(text);
    if(Object.keys(f).length<3) return {fields:f, html:'<div class="plan"><div class="blk"><p>'+esc(text).replace(/\n/g,'<br>')+'</p></div></div>'};
    return {fields:f, solution:(f['Kalvion solution']||'').split('\n')[0], html:'<div class="plan">'+blk(f,'Recommended build','hl')+blk(f,'Problem')+blk(f,'How it works')+
      '<div class="two">'+blk(f,'Data and access needed')+blk(f,'Integrations')+'</div>'+blk(f,'Timeline')+
      '<div class="two">'+blk(f,'Engagement','hl')+blk(f,'Success metric')+'</div>'+blk(f,'Main risk')+'</div>'};
  }
  function model(f){
    var e=(f['Engagement']||'').toLowerCase(), m='Not sure yet';
    ['Full product pod','Fixed-price project','Embedded engineers'].forEach(function(x){ if(e.indexOf(x.toLowerCase())>-1) m=x });
    return m;
  }
  function copy(text,btn,label){
    function ok(){btn.textContent='Copied';setTimeout(function(){btn.textContent=label},1400)}
    if(navigator.clipboard&&window.isSecureContext) navigator.clipboard.writeText(text).then(ok,fb); else fb();
    function fb(){var t=document.createElement('textarea');t.value=text;t.style.position='fixed';t.style.opacity=0;document.body.appendChild(t);t.select();try{document.execCommand('copy');ok()}catch(e){}document.body.removeChild(t)}
  }
  window.KVPlan={parse:parse,render:render,model:model,copy:copy,esc:esc};
})();
