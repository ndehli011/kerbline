// Turns src/game.html (readable) into the small files the browser loads.
// Run:  npm i esbuild terser@5 clean-css@5 three@0.128.0 fflate  then  node build.mjs
import {readFileSync as rd,writeFileSync as wr} from 'fs'; import {createHash} from 'crypto'; import {createRequire} from 'module'; import {gzipSync} from 'zlib'; import {pathToFileURL} from 'url';
const req=createRequire((process.env.KB_MODULES||process.cwd())+'/x.js'); const load=async n=>{ const m=await import(pathToFileURL(req.resolve(n))); return m.default?.minify||m.default?.build||typeof m.default==='function'?m.default:m; };
const esbuild=await load('esbuild'),terser=await load('terser'),CleanCSS=await load('clean-css');
const sha=s=>createHash('sha256').update(s).digest('hex').slice(0,12), src=rd('src/game.html','utf8');
const parts=[...src.matchAll(/<script>([\s\S]*?)<\/script>/g)], three=parts.findIndex(m=>m[1].includes('Three.js Authors'));
if(three!==2) throw new Error('expected install, loading bar, three.js, then the game');
const game=parts.slice(3).map(m=>m[1]).join('\n;\n');
// three.js: only the pieces the game uses
const used=[...new Set([...game.matchAll(/THREE\.([A-Za-z_]\w*)/g)].map(m=>m[1]))], all=await import(pathToFileURL(req.resolve('three/build/three.module.js')));
const miss=used.filter(n=>!(n in all)); if(miss.length) throw new Error('not in three.js: '+miss);
const t=await esbuild.build({stdin:{contents:`import {${used}} from 'three/build/three.module.js'; import {gunzipSync} from 'fflate'; window.THREE={${used}}; window.KBunzip=gunzipSync;`,resolveDir:process.env.KB_MODULES||process.cwd()},bundle:true,minify:true,write:false,format:'iife',target:'es2018',legalComments:'none'});
const THREE_='/* three.js r128, (c) 2010-2021 Three.js Authors, MIT licence */\n'+t.outputFiles[0].text;
const min=async(c,top)=>(await terser.minify(c,{ecma:2020,toplevel:top,compress:{passes:2},mangle:{toplevel:top},format:{comments:false}})).code;
const GAME=await min(game,true); wr('game.js',GAME);
// the Blender models: whole numbers stored as steps from the one before, sorted by kind, then zipped. Nothing is rounded
const win={}; for(const f of ['src/models.js','src/models-era.js','src/models-props.js']) new Function('window',rd(f,'utf8'))(win); const bins={v:[],n:[],i:[],c:[],o:[],u:[]}, at={v:0,n:0,i:0,c:0,o:0,u:0};
const s16=(b,st)=>{ const a=new Int16Array(b.buffer.slice(b.byteOffset,b.byteOffset+b.length)),n=a.length,o=Buffer.alloc(n*2); let p=0; for(let c=0;c<st;c++){ let q=0; for(let i=c;i<n;i+=st){ const d=((a[i]-q)<<16)>>16; q=a[i]; const u=((d<<1)^(d>>15))&65535; o[p]=u&255; o[p+n]=u>>8; p++; } } return o; };
const s8=(b,st)=>{ const o=Buffer.alloc(b.length); let p=0; for(let c=0;c<st;c++){ let q=0; for(let i=c;i<b.length;i+=st){ const d=((b[i]-q)<<24)>>24; q=b[i]; o[p++]=(d<<1)^(d>>7); } } return o; };
const packed=JSON.stringify({M:win.MODELS,S:win.SCENERY},(key,x)=>{ if(!x||typeof x!=='object'||typeof x.v!=='string') return x; const y={...x}; for(const k in bins) if(typeof x[k]==='string'){ const b=Buffer.from(x[k],'base64'); bins[k].push(k==='v'?s16(b,3):k==='u'?s16(b,2):k==='i'?b:s8(b,k==='n'?2:1)); y[k]=b.length; } return y; });
const head=Buffer.from(packed), order=Object.keys(bins), sizes=[head.length,...order.map(k=>bins[k].reduce((a,b)=>a+b.length,0))], H=Buffer.alloc(28); sizes.forEach((v,i)=>H.writeUInt32LE(v,i*4));
const BIN=gzipSync(Buffer.concat([H,head,...order.flatMap(k=>bins[k])]),{level:9}); wr('models.bin',BIN);
const unpack=`window.KBModels=z=>{ const a=KBunzip(new Uint8Array(z)),D=new DataView(a.buffer,a.byteOffset),N=[0,1,2,3,4,5,6].map(i=>D.getUint32(i*4,true)),at={}; let p=28+N[0]; 'vnicou'.split('').forEach((k,i)=>{ at[k]=p; p+=N[i+1]; });
 const u16=(n,st,o)=>{ const m=n/2,r=new Int16Array(m); let j=0; for(let c=0;c<st;c++){ let q=0; for(let i=c;i<m;i+=st){ const u=a[o+j]|a[o+j+m]<<8; j++; q=(q+((u>>>1)^-(u&1)))<<16>>16; r[i]=q; } } return new Uint8Array(r.buffer); }, u8=(n,st,o)=>{ const r=new Uint8Array(n); let j=0; for(let c=0;c<st;c++){ let q=0; for(let i=c;i<n;i+=st){ const u=a[o+j++]; q=(q+((u>>>1)^-(u&1)))&255; r[i]=q; } } return r; };
 const walk=x=>{ if(!x||typeof x!=='object') return; if(typeof x.v==='number'){ for(const k of 'vnicou') if(x[k]!=null){ const n=x[k],o=at[k]; at[k]+=n; x[k]=k==='v'?u16(n,3,o):k==='u'?u16(n,2,o):k==='i'?a.slice(o,o+n):u8(n,k==='n'?2:1,o); } return; } for(const k in x) walk(x[k]); };
 const q=JSON.parse(new TextDecoder().decode(a.subarray(28,28+N[0]))); walk(q); window.MODELS=q.M; window.SCENERY=q.S; };`;
const css=new CleanCSS({level:1}).minify(/<style>([\s\S]*?)<\/style>/.exec(src)[1]); if(css.errors.length) throw new Error(css.errors);
const LIB=THREE_+(await min(unpack,false))+'\n'; wr('three.js',LIB);
const V=[['three.js?v='+sha(LIB),Buffer.byteLength(LIB)],['game.js?v='+sha(GAME),Buffer.byteLength(GAME)],['models.bin?v='+sha(BIN),BIN.length]];
// fetches the files with a real progress count, then runs them in order. kind 'one' has everything inside the page
const boot=`(()=>{ const F=${JSON.stringify(V)},all=F.reduce((a,f)=>a+f[1],0),got=F.map(()=>0),stop=()=>KBLoad.fail('The download stopped. Check the connection.'), add=u=>new Promise((ok,no)=>{ const s=document.createElement('script'); s.src=u; s.onload=ok; s.onerror=no; document.body.append(s); });
 const pull=async(f,i)=>{ const r=await fetch(f[0]); if(!r.ok) throw 0; if(!r.body) return r.arrayBuffer(); const d=r.body.getReader(),P=[]; let n=0; for(;;){ const x=await d.read(); if(x.done) break; P.push(x.value); n+=x.value.length; got[i]=Math.min(n,f[1]); KBLoad.set(got.reduce((a,b)=>a+b)/all*.8,'Loading the game'); } const o=new Uint8Array(n); let p=0; for(const c of P){ o.set(c,p); p+=c.length; } return o; };
 Promise.all(F.map(pull)).then(async B=>{ KBLoad.set(.86,'Unpacking the cars',.6); await add(F[0][0]); await new Promise(r=>setTimeout(r,30)); KBModels(B[2]); KBLoad.set(.9,'Starting the engine',.6); await add(F[1][0]); }).catch(stop); })();`;
let out=src.slice(0,parts[2].index)+'<script>'+await min(boot,false)+'</script>'+src.slice(parts.at(-1).index+parts.at(-1)[0].length);
for(const m of [parts[0],parts[1]]) out=out.replace(m[0],()=>'<script></script>'.replace('><','>'+'\u0001'+parts.indexOf(m)+'<'));
out=out.replace(/\u00010/,(await min(parts[0][1],false)).replace(/\$/g,'$$$$')).replace(/\u00011/,(await min(parts[1][1],false)).replace(/\$/g,'$$$$')).replace(/<style>[\s\S]*?<\/style>/,()=>'<style>'+css.styles+'</style>').replace(/>\n+</g,'>\n<');
const tag=sha(out+rd('src/sw.js','utf8')); if(out.split('000000000000').length!==2) throw new Error('version mark'); wr('index.html',out.replace('000000000000',tag));
const fonts=[...new Set([...css.styles.matchAll(/url\((fonts\/[^)]+)\)/g)].map(m=>m[1]))];
wr('sw.js',await min(rd('src/sw.js','utf8').replace('000000000000',tag).replace('/*BUILT*/',[...V.map(v=>v[0]),...fonts].map(f=>`'${f}',`).join('')),false)+'\n');
// one page with everything inside, for a computer with no internet at all
if(process.env.KB_SINGLE){ const safe=t=>t.replace(/<\/script/gi,'<\\/script'), b64=f=>rd(f).toString('base64'); let one=out.replace(/<link rel="(?:preload|manifest|icon|apple-touch-icon)"[^>]*>/g,'').replace(/url\((fonts\/[^)]+)\)/g,(m,f)=>`url(data:font/woff2;base64,${b64(f)})`), i=one.indexOf('<script>(()=>{const F=['), j=one.indexOf('</script>',i); if(i<0) i=one.search(/<script>\(\(\)=>\{(?:const|let|var) \w+=\[\["three/), j=one.indexOf('</script>',i); if(i<0) throw new Error('loader not found');
 one=one.slice(0,i)+'<script>'+safe(LIB)+'</script><script>KBModels(Uint8Array.from(atob("'+BIN.toString('base64')+'"),c=>c.charCodeAt(0)))</script><script>'+safe(GAME)+one.slice(j); wr(process.env.KB_SINGLE,one); }
console.log('version',tag,'| index',Buffer.byteLength(out),'three',V[0][1],'game',V[1][1],'| three.js parts used',used.length);
