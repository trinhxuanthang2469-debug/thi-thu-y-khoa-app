// Cấu hình của ứng dụng di động
window.TTYK_APP=true;
window.TTYK_API="https://thithugphn.vn/";
(function(){var k='ttyk-sid',s,last=0;try{s=sessionStorage.getItem(k)}catch(e){}
if(!s){var c='ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz23456789',a=new Uint8Array(24);crypto.getRandomValues(a);s='';for(var i=0;i<24;i++)s+=c[a[i]%c.length];try{sessionStorage.setItem(k,s)}catch(e){}}
function ping(){if(document.visibilityState==='hidden')return;var n=Date.now();if(n-last<45000)return;last=n;
var h={'Content-Type':'application/json','X-Requested-With':'ttyk'},t='';try{t=localStorage.getItem('ttyk-token')||''}catch(e){}if(t)h.Authorization='Bearer '+t;
fetch(String(window.TTYK_API||'').replace(/\/$/,'')+'/api/ping',{method:'POST',headers:h,body:JSON.stringify({s:s}),credentials:'omit'}).catch(function(){})}
setTimeout(ping,3000);setInterval(ping,60000);document.addEventListener('visibilitychange',ping)})();
