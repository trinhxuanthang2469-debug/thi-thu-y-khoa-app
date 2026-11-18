const GEM_YK=__BANK.yk,GEM_RH=__BANK.rh,GEM_CT=__BANK.ct,GEM_DP=__BANK.dp;
const mkg=(R,M,N)=>R.map(r=>({v:r[0],vn:r[1],mi:r[2],m:M[r[2]],d:N[r[3]],s:r[4],o:r[5],k:r[6],e:r[7],src:r[8],g:1}));
BYK.push(...mkg(GEM_YK,MUC_YK,NL_YK));BRH.push(...mkg(GEM_RH,MUC_RH,NL_RH));BCT.push(...mkg(GEM_CT,MUC_CT,NL_CT));QDP.push(...mkg(GEM_DP,MUC,NL));
const gemN=B=>B.filter(q=>q.g).length;
delete window.__BANK;
