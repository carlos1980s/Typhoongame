// Downloads that never hang: every request has a deadline and is tried again.
export const wait=ms=>new Promise(r=>setTimeout(r,ms)),limit=(p,ms)=>{let t;return Promise.race([p,new Promise((_,j)=>{t=setTimeout(()=>j(Error('slow')),ms)})]).finally(()=>clearTimeout(t))};
const again=async(f,k)=>{for(let i=0;;i++)try{return await limit(f(i?'?r='+i:''),25000*(i+1))}catch(e){if(i>=k)throw e;await wait(700*(i+1))}};
export const grab=(u,k=3)=>again(q=>import(u+q),k),tex=(l,n,k=3)=>again(q=>l.loadAsync('tex/'+n+'.jpg'+q),k);
