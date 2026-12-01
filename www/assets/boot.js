// Tải ngân hàng câu hỏi có sẵn trong ứng dụng (JSON nén gzip), giải nén rồi khởi động.
(async()=>{
const V='86707a6a55',SIZE=2185497,msg=document.getElementById('boot-msg'),bar=document.getElementById('boot-bar');
const say=t=>{if(msg)msg.textContent=t},pct=p=>{if(bar)bar.style.width=Math.min(100,Math.round(p*100))+'%'};
const load=src=>new Promise((ok,no)=>{const s=document.createElement('script');s.src=src+'?v='+V;s.onload=ok;s.onerror=()=>no(new Error(src));document.body.appendChild(s)});
try{
  const r=await fetch('assets/bank.bin?v='+V);if(!r.ok)throw new Error('HTTP '+r.status);
  const buf=new Uint8Array(await r.arrayBuffer());pct(1);let txt;
  if(buf[0]===0x1f&&buf[1]===0x8b){
    if('DecompressionStream' in window)txt=await new Response(new Blob([buf]).stream().pipeThrough(new DecompressionStream('gzip'))).text();
    else{await load('assets/gunzip.js');txt=new TextDecoder().decode(fflate.gunzipSync(buf))}
  }else txt=new TextDecoder().decode(buf);
  window.__BANK=JSON.parse(txt);
  await load('assets/bank-init.js');await load('assets/app-ui.js');
}catch(e){say('Không mở được ngân hàng câu hỏi. Hãy đóng ứng dụng rồi mở lại.');const b=document.getElementById('boot-retry');if(b){b.hidden=false;b.onclick=()=>location.reload()}}
})();
