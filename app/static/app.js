// Client-side helpers: examples, tabs, pretty print, copy, download
(function(){
  const examples = document.querySelectorAll('.example-btn');
  if(examples) examples.forEach(b=>b.addEventListener('click',()=>{document.querySelector('#prompt').value = b.dataset.example;}));

  function safeJson(obj){try{return JSON.stringify(obj,null,2);}catch(e){return String(obj)} }

  const result = window.__RESULT__ || null;
  if(result){
    const pretty = document.getElementById('prettyJson');
    pretty.textContent = safeJson(result.config);
    const copyBtn = document.getElementById('copyJson');
    const dlBtn = document.getElementById('downloadJson');
    if(copyBtn){copyBtn.addEventListener('click',async ()=>{try{await navigator.clipboard.writeText(pretty.textContent);copyBtn.textContent='Copied ✓';setTimeout(()=>copyBtn.textContent='Copy JSON',1400);}catch(e){copyBtn.textContent='Copy failed'}})}
    if(dlBtn){dlBtn.addEventListener('click',()=>{const blob=new Blob([pretty.textContent],{type:'application/json'});const url=URL.createObjectURL(blob);const a=document.createElement('a');a.href=url;a.download='app-config.json';document.body.appendChild(a);a.click();a.remove();URL.revokeObjectURL(url);});}

    // Tab switching
    const tabs = document.querySelectorAll('.tab-btn');
    tabs.forEach(tab => {
      tab.addEventListener('click', () => {
        tabs.forEach(t => t.classList.remove('active'));
        tab.classList.add('active');
        const key = tab.dataset.tab;
        let content = '';
        if(key === 'full') content = safeJson(result.config);
        else if(key === 'db') content = safeJson(result.config.db || []);
        else if(key === 'api') content = safeJson(result.config.api || []);
        else if(key === 'ui') content = safeJson(result.config.ui || []);
        else if(key === 'auth') content = safeJson(result.config.auth || {});
        pretty.textContent = content;
      });
    });
  }
})();

