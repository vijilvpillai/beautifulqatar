/* The tourist sites as live 3D models. The models are built in Blender (blender/), packed into js/sites/<id>.js and drawn here with three.js.
   Only one site is in memory at a time, and quality follows the device: see TIER and the frame-time check in tick(). */
window.SITE3D=(()=>{
const T=window.THREE;if(!T)return null;
const TAU=Math.PI*2,clamp=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),still=matchMedia('(prefers-reduced-motion:reduce)').matches;
const small=Math.min(screen.width,screen.height)<520,mem=navigator.deviceMemory||4,cores=navigator.hardwareConcurrency||4;
const TIER=mem<=3||(small&&cores<=4)?0:small||mem<=4&&cores<=4?1:2;
const Q=[{dpr:1.25,shadow:1024,aniso:1,tex:256,share:.5,mirror:0,fps:30},{dpr:1.6,shadow:1024,aniso:2,tex:512,share:.8,mirror:0,fps:60},{dpr:2,shadow:2048,aniso:8,tex:512,share:1,mirror:512,fps:60}][TIER];

/* ---------- unpacking ---------- */
function inflate(src,len){ // raw deflate (RFC 1951)
 const out=new Uint8Array(len);let o=0,p=0,b=0,n=0;const bits=k=>{while(n<k){b|=src[p++]<<n;n+=8}const v=b&((1<<k)-1);b>>>=k;n-=k;return v};
 const tree=l=>{const c=new Uint16Array(16),of=new Uint16Array(16),s=new Uint16Array(l.length);for(const x of l)c[x]++;c[0]=0;for(let i=1;i<16;i++)of[i]=of[i-1]+c[i-1];l.forEach((x,i)=>{if(x)s[of[x]++]=i});
  const F=new Int32Array(512).fill(-1);let code=0,k=0;for(let L=1;L<=9;L++){for(let i=0;i<c[L];i++,code++,k++){let r=0;for(let j=0;j<L;j++)r|=(code>>j&1)<<(L-1-j);for(let q=r;q<512;q+=1<<L)F[q]=s[k]<<4|L}code<<=1}return {c,s,F}};
 const get=t=>{while(n<15&&p<src.length){b|=src[p++]<<n;n+=8}const f=t.F[b&511];if(f>=0){const L=f&15;b>>>=L;n-=L;return f>>4}let code=0,first=0,idx=0;for(let L=1;L<16;L++){code|=b&1;b>>>=1;n--;const c=t.c[L];if(code-c<first)return t.s[idx+code-first];idx+=c;first=first+c<<1;code<<=1}throw Error('bad data')};
 const LB=[3,4,5,6,7,8,9,10,11,13,15,17,19,23,27,31,35,43,51,59,67,83,99,115,131,163,195,227,258],LX=[0,0,0,0,0,0,0,0,1,1,1,1,2,2,2,2,3,3,3,3,4,4,4,4,5,5,5,5,0],DB=[1,2,3,4,5,7,9,13,17,25,33,49,65,97,129,193,257,385,513,769,1025,1537,2049,3073,4097,6145,8193,12289,16385,24577],DX=[0,0,0,0,1,1,2,2,3,3,4,4,5,5,6,6,7,7,8,8,9,9,10,10,11,11,12,12,13,13];
 let end=0;while(!end){end=bits(1);const ty=bits(2);if(!ty){p-=n>>3;b=n=0;const l=src[p]|src[p+1]<<8;p+=4;out.set(src.subarray(p,p+l),o);p+=l;o+=l;continue}
  let L,D;if(ty===1){const l=new Uint8Array(288);l.fill(8,0,144);l.fill(9,144,256);l.fill(7,256,280);l.fill(8,280);L=tree(l);D=tree(new Uint8Array(30).fill(5))}
  else{const hl=bits(5)+257,hd=bits(5)+1,hc=bits(4)+4,cl=new Uint8Array(19);for(let i=0;i<hc;i++)cl[[16,17,18,0,8,7,9,6,10,5,11,4,12,3,13,2,14,1,15][i]]=bits(3);const ct=tree(cl),l=new Uint8Array(hl+hd);for(let i=0;i<hl+hd;){const s=get(ct);if(s<16)l[i++]=s;else{const v=s===16?l[i-1]:0;let r=s===16?3+bits(2):s===17?3+bits(3):11+bits(7);while(r--)l[i++]=v}}L=tree(l.subarray(0,hl));D=tree(l.subarray(hl))}
  for(;;){const s=get(L);if(s<256)out[o++]=s;else if(s===256)break;else{let l=LB[s-257]+bits(LX[s-257]);const ds=get(D),d=DB[ds]+bits(DX[ds]);while(l--){out[o]=out[o-d];o++}}}}
 return out}
const raw={},wait={},scripts={};
window.SITE=(id,len,b64)=>{const s=atob(b64),u=new Uint8Array(s.length);for(let i=0;i<s.length;i++)u[i]=s.charCodeAt(i);raw[id]=[u,len]};
const script=src=>scripts[src]=scripts[src]||new Promise((ok,no)=>{const e=document.createElement('script');e.src='js/sites/'+src+'.js';e.onload=()=>{e.remove();ok()};e.onerror=()=>{delete scripts[src];e.remove();no(Error('missing '+src))};document.head.append(e)});
function unpack(id){const [z,len]=raw[id];delete raw[id];const u=inflate(z,len),hl=new DataView(u.buffer).getUint32(0,true),m=JSON.parse(new TextDecoder().decode(u.subarray(4,4+hl)));let o=4+hl;
 const plane=(n,k,wide)=>{const a=wide?new Uint16Array(n*k):new Uint8Array(n*k),h=o+n*k;for(let c=0;c<k;c++){let v=0;for(let i=0;i<n;i++){v+=u[o+c*n+i];if(wide)v+=u[h+c*n+i]<<8;a[i*k+c]=v}}o+=n*k*(wide?2:1);return a};
 m.geo=m.chunks.map(([mat,nv,ni,lo,sp,us])=>{const g=new T.BufferGeometry(),q=plane(nv,3,1),P=new Float32Array(nv*3);for(let i=0;i<nv*3;i++)P[i]=lo[i%3]+q[i]/65535*sp[i%3];const N=new Int8Array(plane(nv,3).buffer),N4=new Float32Array(nv*3);for(let i=0;i<nv*3;i++)N4[i]=N[i]/127;const C=plane(nv,4);
  g.setAttribute('position',new T.BufferAttribute(P,3));g.setAttribute('normal',new T.BufferAttribute(N4,3));g.setAttribute('color',new T.BufferAttribute(C,4,true));if(us){const w=plane(nv,2,1),U=new Float32Array(nv*2);for(let i=0;i<nv*2;i++)U[i]=w[i]/65535*us;g.setAttribute('uv',new T.BufferAttribute(U,2))}
  const I=nv<65536?new Uint16Array(ni):new Uint32Array(ni);let v=0;for(let i=0;i<ni;i++){const z=u[o+i]|u[o+ni+i]<<8|u[o+2*ni+i]<<16;v+=z>>>1^-(z&1);I[i]=v}o+=ni*3;g.setIndex(new T.BufferAttribute(I,1));g.computeBoundingSphere();return [mat,g]});return m}

/* ---------- light through the day ---------- */
const KEY=[ // hour, zenith, horizon, sun colour, sun strength, sky light, night
[4.6,'#0a1230','#26304f','#6f86c0',.5,.42,1],[5.6,'#2f4a7c','#e79a72','#ff9a5c',1.0,.6,.5],[6.6,'#336fbe','#f0d0ac','#ffc890',2.4,.85,.06],[9,'#1f6fd0','#b4d4ec','#fff0d8',3.7,1,0],[12.5,'#1b68cc','#b8d6ec','#fff8ec',4.1,1.05,0],[15.5,'#246cc6','#c8d8e0','#ffeccb',3.7,1,0],[16.9,'#336fb8','#ecd0a6','#ffc583',2.9,.9,.02],[17.8,'#3a4f8c','#f59a5c','#ff8242',1.5,.7,.35],[18.5,'#1c2a5c','#a8607a','#a884b8',.55,.55,.85],[19.4,'#0a1330','#232d50','#6f86c0',.5,.42,1],[23.5,'#070d24','#182140','#6f86c0',.5,.38,1]].map(k=>k.map((x,i)=>i&&i<4?new T.Color(x).convertSRGBToLinear():x));
const SKY=`uniform vec3 top,hor,sun,sunC;uniform float night,time;uniform sampler2D nz;
vec3 skyc(vec3 d,float clouds){float y=max(d.y,0.);vec3 c=mix(hor,top,1.-exp(-y*5.2));c=mix(c,mix(hor,top,.8)*.8,smoothstep(0.,-.75,d.y));float s=max(dot(d,sun),0.);c+=sunC*(.10*pow(s,8.)+.22*pow(s,60.))*(1.-night*.6);
 if(clouds>.0&&d.y>.015){vec2 p=d.xz/(d.y+.12);float n=texture2D(nz,p*.055+time*.0006).r*.62+texture2D(nz,p*.17+vec2(.3)-time*.0009).r*.38;float k=smoothstep(.50,.78,n)*smoothstep(.015,.22,d.y)*.62*clouds;c=mix(c,mix(hor*1.05+sunC*.09,vec3(1.)*(.10+dot(hor,vec3(.5))),.35),k);}
 return c;}`;
const SKYV=`varying vec3 d;void main(){d=position;vec4 p=projectionMatrix*mat4(mat3(viewMatrix))*vec4(position*100.,1.);gl_Position=p.xyww;}`;
const SKYF=`precision highp float;varying vec3 d;${SKY}void main(){vec3 n=normalize(d);vec3 c=skyc(n,1.);float s=dot(n,sun);c+=sunC*2.2*smoothstep(.99945,.99985,s)*step(0.,sun.y);
 vec3 g=floor(n*170.);float r=fract(sin(dot(g,vec3(12.98,78.2,37.7)))*43758.5);c+=night*step(.9985,r)*smoothstep(.03,.4,n.y)*(1.-smoothstep(.1,.5,length(fract(n*170.)-.5)))*1.1;
 gl_FragColor=vec4(c,1.);
 #include <tonemapping_fragment>
 #include <encodings_fragment>
}`;
const WV=`varying vec3 w;varying vec4 sp;void main(){vec4 p=modelMatrix*vec4(position,1.);w=p.xyz;sp=projectionMatrix*viewMatrix*p;gl_Position=sp;}`;
const WF=`precision highp float;varying vec3 w;varying vec4 sp;${SKY}uniform vec3 deep,shal,fogC;uniform float fogD,calm,mir;uniform sampler2D refl;
void main(){vec3 v=cameraPosition-w;float l=length(v);v/=l;vec2 a=texture2D(nz,w.xz*.021+vec2(time*.006,time*.004)).gb-.5,b=texture2D(nz,w.xz*.093-vec2(time*.013,-time*.009)).gb-.5,e=texture2D(nz,w.xz*.0043+time*.001).gb-.5;
 float fade=1./(1.+l*.0035);vec3 n=normalize(vec3((a*.9+b*.7*fade+e*.5)*calm,1.)).xzy;float f=.03+.97*pow(1.-max(dot(n,v),0.),5.);vec3 r=reflect(-v,n);r.y=abs(r.y);vec3 R=skyc(r,.6);
 if(mir>.5){vec2 q=sp.xy/sp.w*.5+.5;R=texture2D(refl,vec2(q.x,1.-q.y)+n.xz*vec2(.16,-.30)).rgb;}
 vec3 c=mix(mix(deep,shal,.35+.4*max(dot(v,vec3(0,1,0)),0.))*(dot(hor+top,vec3(.36))+sunC*.10*max(sun.y,.0)),R,clamp(f+.03,0.,1.));
 c+=sunC*pow(max(dot(r,sun),0.),260.)*3.*step(0.,sun.y);c=mix(c,fogC,1.-exp(-fogD*fogD*l*l));gl_FragColor=vec4(c,1.);
 #include <tonemapping_fragment>
 #include <encodings_fragment>
}`;

/* ---------- materials ----------  roughness, metalness, normal strength, reflections, extra */
const MAT={plaster:[.95,0,.42,.55],stone:[.88,0,1.1,.6],concrete:[.82,0,.5,.7],sand:[1,0,.5,.7],rock:[.97,0,1.5,.6],paving:[.72,0,.6,.7],asphalt:[.93,0,.5,.6],grass:[1,0,.9,.7],wood:[.72,0,.9,.6],metal:[.34,.75,.35,1],tile:[.75,0,1.2,.7],fabric:[.92,0,.4,.8],corten:[.9,.1,.7,.6],tower:[.26,.35,0,1],punched:[.7,0,0,.7],tri:[.62,.05,0,.8],paint:[.55,0,0,.8],gold:[.28,.95,0,1.15],glass:[.06,.55,0,1.25],bulb:[1,0,0,0],leaf:[.95,0,0,.6],prop:[.8,0,0,.7],screen:[.4,0,0,.3]};
const G={night:{value:0},time:{value:0},glow:{value:new T.Color(1,.62,.28)}};let texImg=null;const texC={};
const noiseTex=(()=>{const N=256,h=new Float32Array(N*N);let s=1;const rnd=()=>(s=s*16807%2147483647)/2147483647;for(let o=0,f=4,a=.5;o<6;o++,f*=2,a*=.52){const g=Array.from({length:f*f},rnd);for(let y=0;y<N;y++)for(let x=0;x<N;x++){const u=x/N*f,v=y/N*f,i=u|0,j=v|0,q=u-i,w=v-j,Q=q*q*(3-2*q),W=w*w*(3-2*w),I=(i+1)%f,J=(j+1)%f;h[y*N+x]+=a*((g[j*f+i]*(1-Q)+g[j*f+I]*Q)*(1-W)+(g[J*f+i]*(1-Q)+g[J*f+I]*Q)*W)}}
 const d=new Uint8Array(N*N*4);for(let y=0;y<N;y++)for(let x=0;x<N;x++){const i=y*N+x,X=h[y*N+(x+1)%N]-h[y*N+(x+N-1)%N],Y=h[(y+1)%N*N+x]-h[(y+N-1)%N*N+x];d[i*4]=clamp(h[i])*255;d[i*4+1]=clamp(.5+X*5)*255;d[i*4+2]=clamp(.5+Y*5)*255;d[i*4+3]=255}
 const t=new T.DataTexture(d,N,N,T.RGBAFormat);t.wrapS=t.wrapT=T.RepeatWrapping;t.magFilter=T.LinearFilter;t.minFilter=T.LinearMipmapLinearFilter;t.generateMipmaps=true;t.needsUpdate=true;return t})();
const LIT={tower:1,punched:1,tri:1};
async function tex(name){if(texC[name])return texC[name];if(!texImg){await script('tex');texImg=window.SITE_TEX}if(!texImg[name])return null;const im=new Image();im.src=texImg[name];await im.decode();const N=Q.tex,cv=()=>{const c=document.createElement('canvas');c.width=c.height=N;return c},mk=c=>{const t=new T.CanvasTexture(c);t.wrapS=t.wrapT=T.RepeatWrapping;t.anisotropy=Q.aniso;return t};
 const a=cv();a.getContext('2d').drawImage(im,0,0,512,512,0,0,N,N);const b=cv(),x=b.getContext('2d');x.drawImage(im,512,0,512,512,0,0,N,N);
 if(!LIT[name]){const d=x.getImageData(0,0,N,N),h=new Float32Array(N*N);for(let i=0;i<N*N;i++)h[i]=d.data[i*4];for(let j=0;j<N;j++)for(let i=0;i<N;i++){const k=(j*N+i)*4,X=h[j*N+(i+N-1)%N]-h[j*N+(i+1)%N],Y=h[(j+1)%N*N+i]-h[(j+N-1)%N*N+i],s=.022*N/512*2,l=1/Math.hypot(X*s,Y*s,1);d.data[k]=(X*s*l*.5+.5)*255;d.data[k+1]=(Y*s*l*.5+.5)*255;d.data[k+2]=(l*.5+.5)*255}x.putImageData(d,0,0)}
 return texC[name]=[mk(a),mk(b)]}
const MOVE={palm:'sway',tree:'sway',mangrove:'sway',camel:'legs',rider:'legs',gull:'flap'};
async function material(name,kind,meta){const [ro,me,ns,env]=MAT[name],t=await tex(name),m=new T.MeshStandardMaterial({roughness:ro,metalness:me,envMapIntensity:env,vertexColors:true});
 if(name==='bulb'){m.emissive.set('#fff')}if(t){m.map=t[0];if(LIT[name]){m.emissive.set('#fff');m.emissiveMap=t[1]}else if(TIER){m.normalMap=t[1];m.normalScale.set(ns,ns)}}
 if(LIT[name])m.extensions={derivatives:true};if(kind==='palm'||kind==='tree'||kind==='shrub'||kind==='mangrove'||kind==='gull')m.side=T.DoubleSide;
 m.onBeforeCompile=s=>{s.uniforms.uN=G.night;s.uniforms.uT=G.time;s.uniforms.uG=G.glow;const mv=MOVE[kind];
  s.vertexShader='uniform float uT;\n'+s.vertexShader;
  if(mv){const at='vec4 ip=vec4(0.);\n#ifdef USE_INSTANCING\nip=instanceMatrix[3];\n#endif\n';s.vertexShader=s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\n'+at+(mv==='sway'?'float q=uT*1.3+ip.x*.21+ip.z*.17;transformed.x+=color.a*(sin(q)*.16+sin(q*2.7)*.05);transformed.z+=color.a*cos(q*.8)*.12;transformed.y+=color.a*sin(q*1.9+position.x)*.07;':
   mv==='legs'?'if(color.a>.1){float q=sin(uT*5.2+ip.x*.9+ip.z*.7+(color.a>.5?0.:3.14))*.42*max(0.,1.25-position.y)/1.25;transformed.x+=q;transformed.y+=abs(q)*.12;}else transformed.y+=sin(uT*10.4+ip.x)*.02;':'transformed.y+=color.a*sin(uT*7.+ip.w+ip.x)*.55;'))}
  // colours are stored in sRGB with the baked shade already in them; alpha is the share of evening floodlight
  s.fragmentShader='uniform float uN;uniform vec3 uG;float wh(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}\n'+s.fragmentShader.replace('#include <color_fragment>','vec3 tint=pow(vColor.rgb,vec3(2.2));diffuseColor.rgb*=tint'+(/sand|paving|rock/.test(name)?'*.80':'')+';')
   .replace('#include <map_fragment>',t?(LIT[name]?'diffuseColor.rgb*=texture2D(map,vUv).r*'+(name==='tri'?'2.7':'2.')+';':'diffuseColor.rgb*=texture2D(map,vUv).r*2.*(.72+.56*texture2D(map,vUv*.117+.37).r);'):'')
   .replace('#include <emissivemap_fragment>',LIT[name]?'float lt=texture2D(emissiveMap,vUv).r;totalEmissiveRadiance=vec3(0.);'+(name==='tri'?'vec3 wl=vec3(1.,.72,.40)*.8;'+(meta&&meta.glow?'totalEmissiveRadiance+=tint*vec3('+meta.glow+')*uN*(.7+texture2D(map,vUv).r);':''):'vec2 wc=vUv*'+(name==='tower'?'12.':'6.')+',wi=floor(wc);float wd=max(fwidth(wc.x),fwidth(wc.y)),wa=wh(wi),wb=wh(vec2(floor(wi.x/6.)+31.,wi.y)),wo=mix(step(.93-.62*wb*wb,wa)*(.45+.55*wh(wi+7.)),.18,smoothstep(.45,1.1,wd));vec3 wl=mix(vec3(1.,.70,.38),vec3(.86,.93,1.),step(.62,wb)*.75)*wo*1.05;')+'totalEmissiveRadiance+=lt*uN*wl+diffuseColor.rgb*uG*vColor.a*uN*'+(name==='tri'?'1.4':'.5')+';':
    name==='bulb'?'totalEmissiveRadiance=tint*(.12+uN*2.4);':name==='screen'?'totalEmissiveRadiance=tint*1.1;':name==='glass'?'totalEmissiveRadiance=vec3(1.,.66,.34)*uN*.34;':name==='prop'?(kind==='lamp'?'totalEmissiveRadiance=tint*step(.75,vColor.r)*uN*3.;':/car|suv|tram/.test(kind)?'totalEmissiveRadiance=tint*step(.78,vColor.r)*step(.02,vColor.r-vColor.b)*vColor.a*uN*2.5;':kind==='yacht'||kind==='dhow'?'totalEmissiveRadiance=diffuseColor.rgb*uG*uN*.3;':'totalEmissiveRadiance=diffuseColor.rgb*uG*uN*.10;'):'totalEmissiveRadiance=diffuseColor.rgb*uG*vColor.a*uN*2.3;')
   .replace('#include <alphatest_fragment>','diffuseColor.a=1.;')};
 m.customProgramCacheKey=()=>name+'|'+(meta&&meta.glow||'')+'|'+(MOVE[kind]||'')+'|'+(/car|suv|tram/.test(kind)?'v':/yacht|dhow/.test(kind)?'b':kind==='lamp'?'l':'');return m}

/* ---------- the stage ---------- */
let R=null,canvas,host=null,cur=null,seq=0,raf=0,last=0,acc=0,dprK=1,slow=0,undo=null,frames=0,hour=17,envT=null,pm=null,rt=null,paused=false,vis=true,onstate=()=>{},inline=false;
const sc=new T.Scene(),cam=new T.PerspectiveCamera(42,1,.5,6000),mcam=new T.PerspectiveCamera(),sunL=new T.DirectionalLight('#fff',3),hemi=new T.HemisphereLight('#fff','#d8c3a0',.5),skyU={top:{value:new T.Color},hor:{value:new T.Color},sun:{value:new T.Vector3(0,1,0)},sunC:{value:new T.Color},night:G.night,time:G.time,nz:{value:noiseTex}};
const sky=new T.Mesh(new T.IcosahedronGeometry(1,3),new T.ShaderMaterial({uniforms:skyU,vertexShader:SKYV,fragmentShader:SKYF,side:T.BackSide,depthWrite:false}));sky.frustumCulled=false;sky.renderOrder=5;
const envSc=new T.Scene();envSc.add(new T.Mesh(new T.SphereGeometry(50,24,16),new T.ShaderMaterial({uniforms:Object.assign({gr:{value:new T.Color}},skyU),side:T.BackSide,vertexShader:'varying vec3 d;void main(){d=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',fragmentShader:`precision highp float;varying vec3 d;uniform vec3 gr;${SKY}void main(){vec3 n=normalize(d);vec3 c=n.y>0.?skyc(n,.6):mix(hor,gr,smoothstep(0.,-.15,n.y));gl_FragColor=vec4(c,1.);
 #include <encodings_fragment>
}`})));
const envM=envSc.children[0].material;sc.add(sky,sunL,sunL.target,hemi);sc.fog=new T.FogExp2('#fff',.001);
function boot(){if(R)return true;canvas=document.createElement('canvas');canvas.className='s3c';canvas.tabIndex=0;canvas.setAttribute('role','img');
 try{R=new T.WebGLRenderer({canvas,antialias:TIER>0,powerPreference:TIER?'high-performance':'default',stencil:false})}catch(e){R=null;return false}
 R.outputEncoding=T.sRGBEncoding;R.toneMapping=T.ACESFilmicToneMapping;R.toneMappingExposure=.82;R.shadowMap.enabled=true;R.shadowMap.type=T.PCFSoftShadowMap;R.shadowMap.autoUpdate=false;R.physicallyCorrectLights=false;
 pm=new T.PMREMGenerator(R);canvas.addEventListener('webglcontextlost',e=>{e.preventDefault();if(e.target!==canvas)return;stop();onstate('lost')});bind(canvas);return true}
function shutdown(){stop();clear();if(rt){rt.dispose();rt=null}if(envT){envT.dispose();envT=null;sc.environment=null}for(const k in texC){texC[k].forEach(t=>t.dispose());delete texC[k]}if(pm){pm.dispose();pm=null}if(R){const r=R;R=null;r.dispose();r.forceContextLoss()}if(canvas){canvas.remove();canvas=null}host=null}
function clear(){if(!cur)return;sc.remove(cur.g);cur.g.traverse(o=>{if(o.geometry)o.geometry.dispose();if(o.material){for(const k of ['map','alphaMap'])if(o.material[k]&&o.material[k].own)o.material[k].dispose();o.material.dispose()}if(o.isInstancedMesh)o.dispose()});cur=null;if(R)R.renderLists.dispose()}

const M4=new T.Matrix4,QT=new T.Quaternion,E=new T.Euler,V=new T.Vector3,S=new T.Vector3,Cc=new T.Color;
const place=(im,i,x,y,z,rot,s,pitch=0,roll=0)=>{E.set(roll,rot,pitch,'YXZ');im.setMatrixAt(i,M4.compose(V.set(x,y,z),QT.setFromEuler(E),S.set(s,s,s)))};
const PAINT=['#f3f3f1','#f3f3f1','#e4e5e4','#23262b','#8d9298','#6b1c2b','#b9b3a4','#2f4660'],TOPS=['#4f7fa8','#b8574c','#d9b65f','#7f9f7a','#e6e2da','#5b5f77'];
let props=null;
async function prop(kind,n,col){if(!props){await script('props');props={}}if(!props[kind]&&raw['p_'+kind])props[kind]=unpack('p_'+kind);const im=new T.InstancedMesh(props[kind].geo[0][1].clone(),await material('prop',kind),n);im.frustumCulled=false;if(col)for(let i=0;i<n;i++)im.setColorAt(i,Cc.set(col(i)));return im}
function glowTex(){const c=document.createElement('canvas');c.width=c.height=64;const x=c.getContext('2d'),g=x.createRadialGradient(32,32,0,32,32,32);g.addColorStop(0,'#fff');g.addColorStop(.12,'#ffffffb0');g.addColorStop(.4,'#ffffff30');g.addColorStop(1,'#ffffff00');x.fillStyle=g;x.fillRect(0,0,64,64);const t=new T.CanvasTexture(c);t.own=1;return t}
function flagTex(){const c=document.createElement('canvas');c.width=220;c.height=88;const x=c.getContext('2d');x.fillStyle='#fff';x.fillRect(0,0,220,88);x.fillStyle='#8a1538';x.beginPath();x.moveTo(220,0);x.lineTo(62,0);for(let i=0;i<9;i++){x.lineTo(84,(i+.5)*88/9);x.lineTo(62,(i+1)*88/9)}x.lineTo(220,88);x.fill();const t=new T.CanvasTexture(c);t.own=1;return t}

async function load(id){const my=++seq;onstate('loading',id);await script(id);await script('props');await script('tex');if(my!==seq)return false;if(!R&&!boot())throw Error('no webgl');
 const m=unpack(id);delete scripts[id];const g=new T.Group(),up=[];const upd=f=>up.push(f);
 for(const [name,geo] of m.geo){const me=new T.Mesh(geo,await material(name,'',m));me.castShadow=!/sand|paving|asphalt|grass|bulb/.test(name)||(m.relief&&name==='sand');me.receiveShadow=name!=='bulb'&&name!=='glass';g.add(me)}
 let seed=7;const rnd=()=>(seed=seed*16807%2147483647)/2147483647;const SOFT=/palm|tree|shrub|mangrove|umbrella|car|suv|bench/;
 for(const k in m.inst){let L=m.inst[k];if(SOFT.test(k)&&Q.share<1&&L.length>10)L=L.filter((_,i)=>i*Q.share%1<Q.share);const paint=/car|suv/.test(k),im=await prop(k,L.length,k==='guest'?()=>TOPS[rnd()*TOPS.length|0]:L.some(a=>a[5])?i=>L[i][5]||'#fff':paint?()=>PAINT[rnd()*PAINT.length|0]:null);L.forEach((a,i)=>place(im,i,a[0],a[2],-a[1],a[3],a[4]));im.castShadow=!/lamp|shrub/.test(k)||TIER>1;im.receiveShadow=true;g.add(im)}
 // people, cars and camels on their paths
 const blobs=[];const track=(P,loop)=>{const p=P.map(q=>new T.Vector3(q[0],q[2],-q[1])),L=[0];for(let i=1;i<p.length;i++)L.push(L[i-1]+p[i].distanceTo(p[i-1]));const len=L[L.length-1];return {len,at(s,o){let i=1;while(i<p.length-1&&L[i]<s)i++;const k=clamp((s-L[i-1])/(L[i]-L[i-1]||1));o.lerpVectors(p[i-1],p[i],k);return Math.atan2(-(p[i].z-p[i-1].z),p[i].x-p[i-1].x)}}};
 const A=new T.Vector3;
 {const by={man:[],woman:[],guest:[]},ks=['man','woman','guest','man'];m.walk.forEach(w=>{const t=track(w.p),n=Math.max(1,Math.round(w.n*Q.share));for(let i=0;i<n;i++)by[ks[rnd()*4|0]].push({t,s:rnd()*t.len*2,v:.9+rnd()*.5,o:(rnd()-.5)*1.6,h:.94+rnd()*.12})});
  for(const k in by){const L=by[k];if(!L.length)continue;const im=await prop(k,L.length,k==='guest'?()=>TOPS[rnd()*TOPS.length|0]:null);im.receiveShadow=false;g.add(im);L.forEach(a=>{a.b=blobs.length;blobs.push([0,0,0,.42])});upd((t,dt)=>{L.forEach((a,i)=>{a.s=(a.s+a.v*dt)%(a.t.len*2);const back=a.s>a.t.len,r=a.t.at(back?a.t.len*2-a.s:a.s,A)+(back?Math.PI:0),x=A.x+Math.sin(r)*a.o,z=A.z+Math.cos(r)*a.o;place(im,i,x,A.y+Math.abs(Math.sin(t*5+i*2))*.035,z,r+Math.PI/2,a.h,0,Math.sin(t*5+i*2)*.03);const b=blobs[a.b];b[0]=x;b[1]=A.y+.03;b[2]=z});im.instanceMatrix.needsUpdate=true})}}
 for(const d of m.drive){const t=track(d.p),n=Math.max(1,Math.round(d.n*Q.share)),im=await prop(d.k,n,/car|suv/.test(d.k)?()=>PAINT[rnd()*PAINT.length|0]:null),L=Array.from({length:n},(_,i)=>({s:(i+rnd()*.5)/n*t.len,b:blobs.push([0,0,0,/tram/.test(d.k)?0:d.k==='rider'||d.k==='camel'?1.1:2.1])-1}));im.castShadow=false;g.add(im);upd((q,dt)=>{L.forEach((a,i)=>{a.s=(a.s+d.v*dt)%t.len;const r=t.at(a.s,A);place(im,i,A.x,A.y,A.z,r,1);const b=blobs[a.b];b[0]=A.x;b[1]=A.y+.04;b[2]=A.z});im.instanceMatrix.needsUpdate=true})}
 if(blobs.length){const im=new T.InstancedMesh(new T.PlaneGeometry(2,2).rotateX(-Math.PI/2),new T.MeshBasicMaterial({map:glowTex(),color:'#000',transparent:true,opacity:.62,depthWrite:false,polygonOffset:true,polygonOffsetFactor:-2,polygonOffsetUnits:-2}),blobs.length);im.frustumCulled=false;im.renderOrder=6;g.add(im);upd(()=>{blobs.forEach((b,i)=>place(im,i,b[0],b[1],b[2],0,b[3]*1.5));im.instanceMatrix.needsUpdate=true})}
 // boats
 {const by={};m.boats.forEach(b=>(by[b[0]]=by[b[0]]||[]).push(b));const lv=m.water?m.water.z||0:0;for(const k in by){const L=by[k],im=await prop(k,L.length);im.receiveShadow=true;g.add(im);const ph=L.map(()=>rnd()*9);upd(t=>{L.forEach((b,i)=>{const w=t*.7+ph[i],go=b[4]?Math.sin(t*3/b[4]+ph[i])*b[4]:0,f=b[4]&&Math.cos(t*3/b[4]+ph[i])<0?Math.PI:0;place(im,i,b[1]+Math.cos(b[3])*go,lv+Math.sin(w)*.12,-b[2]-Math.sin(b[3])*go,b[3]+f,b[5],Math.sin(w*.9)*.014,Math.sin(w*1.2)*.028)});im.instanceMatrix.needsUpdate=true})}}
 if(m.birds){const n=Math.ceil(m.birds*Q.share),im=await prop('gull',n),L=Array.from({length:n},()=>[rnd()*TAU,12+rnd()*40,14+rnd()*16,.12+rnd()*.12,1+rnd()*.7]),c=m.cam.t;g.add(im);upd(t=>{L.forEach((b,i)=>{const a=b[0]+t*b[3];place(im,i,c[0]+Math.cos(a)*b[1],b[2]+Math.sin(t*.6+i)*2,-c[1]+Math.sin(a)*b[1],-a-Math.PI/2,b[4],0,-.3)});im.instanceMatrix.needsUpdate=true})}
 // lamps at night, and the warm pools under them
 if(m.lights.length){const L=m.lights,ge=new T.BufferGeometry();ge.setAttribute('position',new T.Float32BufferAttribute(L.flatMap(l=>[l[0],l[2],-l[1]]),3));ge.setAttribute('color',new T.Float32BufferAttribute(L.flatMap(l=>{Cc.set(l[4]);return [Cc.r,Cc.g,Cc.b]}),3));ge.setAttribute('size',new T.Float32BufferAttribute(L.map(l=>l[3]),1));
  const pt=new T.Points(ge,new T.ShaderMaterial({uniforms:{uN:G.night,map:{value:glowTex()},px:{value:1}},vertexShader:'attribute vec3 color;attribute float size;varying vec3 c;uniform float px;void main(){c=color;vec4 p=modelViewMatrix*vec4(position,1.);p.z+=.5;gl_Position=projectionMatrix*p;gl_PointSize=clamp(size*px/-p.z,1.5,220.);}',fragmentShader:'uniform sampler2D map;uniform float uN;varying vec3 c;void main(){float a=texture2D(map,gl_PointCoord).a;gl_FragColor=vec4(c*a*uN*1.1,1.);}',blending:T.AdditiveBlending,transparent:true,depthWrite:false}));pt.frustumCulled=false;pt.renderOrder=8;g.add(pt);cam.userData.pt=pt;
  const la=(m.inst.lamp||[]);if(la.length){const im=new T.InstancedMesh(new T.PlaneGeometry(2,2).rotateX(-Math.PI/2),new T.MeshBasicMaterial({map:glowTex(),color:'#ffb56a',blending:T.AdditiveBlending,transparent:true,depthWrite:false,polygonOffset:true,polygonOffsetFactor:-3,polygonOffsetUnits:-3}),la.length);la.forEach((a,i)=>place(im,i,a[0],a[2]+.12,-a[1],0,8));im.frustumCulled=false;im.renderOrder=7;g.add(im);upd(()=>{im.visible=G.night.value>.05;im.material.opacity=G.night.value*.5})}}
 if(m.flags.length){const tx=flagTex();m.flags.forEach(f=>{const w=f[3],h=w*.42,ge=new T.PlaneGeometry(w,h,14,3).translate(w/2,-h/2,0),me=new T.Mesh(ge,new T.MeshStandardMaterial({map:tx,side:T.DoubleSide,roughness:.9}));tx.encoding=T.sRGBEncoding;me.position.set(f[0],f[2],-f[1]);me.rotation.y=.5;g.add(me);const p=ge.attributes.position,x0=p.array.slice();upd(t=>{for(let i=0;i<p.count;i++){const x=x0[i*3];p.setZ(i,Math.sin(x*3.4/w*2-t*6)*.06*x);p.setY(i,x0[i*3+1]-x*.10+Math.sin(x*2-t*4)*.012*x)}p.needsUpdate=true})})}
 if(m.fountains.length){const P=[];m.fountains.forEach(f=>{const n=Math.round(f[5]*Q.share);for(let i=0;i<n;i++)P.push([f[0],f[2],-f[1],f[3],f[4],rnd()])});const ge=new T.BufferGeometry();ge.setAttribute('position',new T.Float32BufferAttribute(P.flatMap(p=>p.slice(0,3)),3));ge.setAttribute('k',new T.Float32BufferAttribute(P.flatMap(p=>[p[3],p[4],p[5],rnd()]),4));
  const pt=new T.Points(ge,new T.ShaderMaterial({uniforms:{uT:G.time,uN:G.night,px:{value:1},map:{value:glowTex()}},vertexShader:'attribute vec4 k;uniform float uT,px;varying float a;void main(){float T0=2.*sqrt(k.x/4.9),t=fract(uT/T0*(.92+.16*k.w)+k.z);vec3 p=position;float s=t*T0;p.y+=k.x*4.*t*(1.-t)*(.86+.14*k.w);float q=k.w*6.283+k.z*40.;p.xz+=vec2(cos(q),sin(q))*k.y*(.25+t);a=.75-.45*t;vec4 v=modelViewMatrix*vec4(p,1.);gl_Position=projectionMatrix*v;gl_PointSize=clamp((.35+.35*t)*px/-v.z,1.,40.);}',fragmentShader:'uniform sampler2D map;uniform float uN;varying float a;void main(){float k=texture2D(map,gl_PointCoord).a*a;gl_FragColor=vec4(mix(vec3(.93,.96,1.),vec3(1.,.8,.5),uN*.7),k);}',transparent:true,depthWrite:false}));pt.frustumCulled=false;pt.renderOrder=9;g.add(pt);cam.userData.fp=pt}else cam.userData.fp=null;
 if(!m.lights.length)cam.userData.pt=null;
 if(m.water){const w=new T.Mesh(new T.PlaneGeometry(m.water.s||6000,m.water.s||6000).rotateX(-Math.PI/2),new T.ShaderMaterial({uniforms:Object.assign({deep:{value:new T.Color(m.water.deep||'#0c4a5c').convertSRGBToLinear()},shal:{value:new T.Color(m.water.shal||'#2f9a9c').convertSRGBToLinear()},fogC:{value:sc.fog.color},fogD:{value:1},calm:{value:m.water.calm||.35},mir:{value:0},refl:{value:null}},skyU),vertexShader:WV,fragmentShader:WF}));w.position.set((m.water.at||[0,0])[0],m.water.z||0,-(m.water.at||[0,0])[1]);w.userData.water=1;g.add(w);m.w=w}
 if(my!==seq){g.traverse(o=>{if(o.geometry)o.geometry.dispose()});return false}
 clear();cur={id,m,g,up};sc.add(g);const c=m.cam;view={az:c.az,el:c.el,d:c.d*(aspect()<.8?Math.min(1.5,1.02/aspect()*(c.tall||.75)):1),tx:c.t[0],ty:c.t[2],tz:-c.t[1]};view.d=clamp(view.d,0,(c.max||c.d*2));goal=Object.assign({},view);if(!still)view.d*=1.28;idle=9;sky.visible=!m.indoor;sunL.castShadow=!m.indoor;
 const r=c.sh||c.d*.75;sunL.shadow.mapSize.set(Q.shadow,Q.shadow);if(sunL.shadow.map){sunL.shadow.map.dispose();sunL.shadow.map=null}const k=sunL.shadow.camera;k.left=k.bottom=-r;k.right=k.top=r;k.near=1;k.far=r*6;k.updateProjectionMatrix();sunL.shadow.bias=-.0006;sunL.shadow.normalBias=r/Q.shadow*2.2;cur.r=r;
 cam.near=m.near||Math.max(.3,c.d*.012);cam.far=m.far||6000;light(true);size();R.compile(sc,cam);onstate('ready',id);go();return true}

let lh=-9,envAt=0;
function light(now){if(!cur)return;const m=cur.m,h=clamp(hour,4.6,23.5);let i=1;while(i<KEY.length-1&&KEY[i][0]<h)i++;const a=KEY[i-1],b=KEY[i],k=clamp((h-a[0])/(b[0]-a[0]));
 skyU.top.value.lerpColors(a[1],b[1],k);skyU.hor.value.lerpColors(a[2],b[2],k);const day=h>5.55&&h<18.05,q=(h-5.6)/12.3*Math.PI;G.night.value=m.indoor?.75:a[6]+(b[6]-a[6])*k;skyU.sunC.value.lerpColors(a[3],b[3],k);
 const st=a[4]+(b[4]-a[4])*k;if(day)skyU.sun.value.set(Math.cos(q),Math.max(.045,Math.sin(q)*.92),.42).normalize();else skyU.sun.value.set(-.45,.62,.5).normalize();
 if(m.indoor){skyU.top.value.set(m.indoor[0]).convertSRGBToLinear();skyU.hor.value.set(m.indoor[1]).convertSRGBToLinear();skyU.sunC.value.set('#000')}
 sunL.color.copy(skyU.sunC.value);if(m.indoor)sunL.color.set('#fff1da');sunL.intensity=m.indoor?.7:st*.84;const t=m.cam.sc||m.cam.t;sunL.target.position.set(t[0],0,-t[1]);sunL.position.copy(sunL.target.position).addScaledVector(m.indoor?V.set(.3,1,.4).normalize():skyU.sun.value,cur.r*3);sunL.target.updateMatrixWorld();
 sc.fog.color.copy(skyU.hor.value).multiplyScalar(.96);const fd=(m.fog||.00055);sc.fog.density=m.indoor?.0005:fd;if(m.w)m.w.material.uniforms.fogD.value=fd;sky.material.uniforms=skyU;
 R.shadowMap.needsUpdate=true;R.toneMappingExposure=m.indoor?.8:.76+.42*G.night.value;const envE=a[5]+(b[5]-a[5])*k;
 const n=performance.now();if(now||n-envAt>220){envAt=n;envM.uniforms.gr.value.set(m.ground).convertSRGBToLinear().multiplyScalar((m.indoor?.5:.12+.10*st)*(1-.75*(m.indoor?0:G.night.value)));const old=envT;const tm=R.toneMapping;envT=pm.fromScene(envSc,.02,.1,100);R.toneMapping=tm;sc.environment=envT.texture;if(old)old.dispose();lh=hour}
 hemi.intensity=m.indoor?.75:.62*envE*(1-.62*G.night.value);hemi.color.copy(skyU.hor.value).lerp(Cc.set('#fff'),.45);hemi.groundColor.set(m.ground).convertSRGBToLinear().multiplyScalar(m.bounce||1)}

/* ---------- camera ---------- */
let view={az:0,el:.3,d:100,tx:0,ty:0,tz:0},goal=Object.assign({},view),idle=9;const pts=new Map;let pinch=0;
const lim=()=>{const c=cur.m.cam;goal.el=clamp(goal.el,c.lo??.04,c.hi??1.35);goal.d=clamp(goal.d,c.min||c.d*.35,(c.max||c.d*1.9)*(aspect()<.8?1.25:1));if(c.swing){goal.az=clamp(goal.az,c.az-c.swing,c.az+c.swing)}};
function bind(c){c.addEventListener('pointerdown',e=>{pts.set(e.pointerId,[e.clientX,e.clientY]);try{c.setPointerCapture(e.pointerId)}catch(_){}idle=0});
 c.addEventListener('pointermove',e=>{const p=pts.get(e.pointerId);if(!p||!cur)return;const dx=e.clientX-p[0],dy=e.clientY-p[1];p[0]=e.clientX;p[1]=e.clientY;idle=0;if(pts.size===1){const k=3.4/Math.min(700,c.clientWidth||700);goal.az-=dx*k;goal.el+=dy*k*.8}else if(pts.size===2){const [a,b]=[...pts.values()],l=Math.hypot(a[0]-b[0],a[1]-b[1]);if(pinch)goal.d*=pinch/l;pinch=l}lim();wake()});
 const up=e=>{pts.delete(e.pointerId);pinch=0};c.addEventListener('pointerup',up);c.addEventListener('pointercancel',up);c.addEventListener('lostpointercapture',up);
 c.addEventListener('wheel',e=>{if(inline||!cur)return;e.preventDefault();goal.d*=Math.exp(clamp(e.deltaY,-90,90)*.0022);idle=0;lim();wake()},{passive:false});
 c.addEventListener('keydown',e=>{const k={ArrowLeft:[-.14,0,1],ArrowRight:[.14,0,1],ArrowUp:[0,.08,1],ArrowDown:[0,-.08,1],'+':[0,0,.88],'=':[0,0,.88],'-':[0,0,1.14]}[e.key];if(!k||!cur)return;e.preventDefault();e.stopPropagation();goal.az+=k[0];goal.el+=k[1];goal.d*=k[2];idle=0;lim();wake()})}
const aspect=()=>host?host.clientWidth/Math.max(1,host.clientHeight):1;
function size(){if(!R||!host)return;const w=host.clientWidth,h=host.clientHeight;if(!w||!h)return;const px=Math.min(devicePixelRatio||1,Q.dpr)*dprK;R.setPixelRatio(px);R.setSize(w,h,false);cam.aspect=w/h;cam.fov=w<h?50:40;cam.updateProjectionMatrix();const s=h*px/(2*Math.tan(cam.fov*Math.PI/360));for(const k of ['pt','fp'])if(cam.userData[k])cam.userData[k].material.uniforms.px.value=s;wake()}
const CP=new T.Plane(new T.Vector3(0,1,0),0);
function mirror(){const w=cur.m.w;if(!w||!Q.mirror||cur.m.water.far)return;if(!rt)rt=new T.WebGLRenderTarget(Q.mirror,Q.mirror,{minFilter:T.LinearFilter,magFilter:T.LinearFilter,type:T.HalfFloatType});const y=w.position.y;
 mcam.copy(cam,false);mcam.position.y=2*y-cam.position.y;const t=V.set(cam.userData.t.x,2*y-cam.userData.t.y,cam.userData.t.z);mcam.up.set(0,1,0);mcam.lookAt(t);mcam.updateMatrixWorld();mcam.projectionMatrix.copy(cam.projectionMatrix);CP.constant=-y+.05;
 const tm=R.toneMapping,en=R.outputEncoding;w.visible=false;R.toneMapping=T.NoToneMapping;R.clippingPlanes=[CP];R.setRenderTarget(rt);R.clear();R.render(sc,mcam);R.setRenderTarget(null);R.clippingPlanes=[];R.toneMapping=tm;w.visible=true;const u=w.material.uniforms;u.mir.value=1;u.refl.value=rt.texture}
function tick(n){raf=0;if(!cur||!R||paused||!vis||document.hidden)return;raf=requestAnimationFrame(tick);
 const el=n-last;if(Q.fps<60&&el<1000/Q.fps-4)return;const dt=Math.min(.06,el/1000||.016);last=n;
 // too slow for this device: first no mirror, then fewer pixels, step by step. If a step brings nothing, the display is the limit (many run at 30), so it is undone and quality stays
 if(el<400&&el>0){acc+=el;frames++;if(frames>=40){const ms=acc/frames,lim2=1000/Q.fps*1.45;frames=acc=0;
  if(undo){const u=undo;undo=null;if(ms>u.ms*.9){u.back();slow=9}}
  if(ms>lim2&&slow<6){slow++;const m0=Q.mirror,d0=dprK,put=(m,d)=>{Q.mirror=m;dprK=d;if(!m&&cur&&cur.m.w)cur.m.w.material.uniforms.mir.value=0;size()};undo={ms,back:()=>put(m0,d0)};if(m0&&cur.m.w&&!cur.m.water.far)put(0,d0);else put(m0,Math.max(.55,dprK*.8))}}}
 step(dt)}
function step(dt){const m=cur.m,c=m.cam;if(!still)G.time.value+=dt;idle+=dt;
 if(idle>2.5&&!still){if(m.spin)cur.g.rotation.y+=dt*m.spin*Math.min(1,(idle-2.5));else if(c.swing)goal.az=c.az+Math.sin(G.time.value*.12)*c.swing*.55*Math.min(1,(idle-2.5)/6)+(goal.az-c.az)*Math.max(0,1-(idle-2.5)/6);else goal.az+=dt*.05*Math.min(1,(idle-2.5)/2)}
 const k=still?1:1-Math.exp(-dt*(idle<2?14:2.2));for(const q in view)view[q]+=(goal[q]-view[q])*k;
 if(Math.abs(lh-hour)>.02)light();
 for(const f of cur.up)f(G.time.value,still?0:dt);
 const e=view.el,t=cam.userData.t=cam.userData.t||new T.Vector3;t.set(view.tx,view.ty,view.tz);cam.position.set(t.x+Math.sin(view.az)*Math.cos(e)*view.d,Math.max(t.y+Math.sin(e)*view.d,(m.floor??.6)),t.z+Math.cos(view.az)*Math.cos(e)*view.d);cam.lookAt(t);cam.updateMatrixWorld();
 if(m.spin)R.shadowMap.needsUpdate=true;mirror();R.render(sc,cam);if(still&&Math.abs(goal.az-view.az)<1e-4&&Math.abs(lh-hour)<.02)stop()}
function go(){if(!raf&&cur&&!paused){last=performance.now()-16;raf=requestAnimationFrame(tick)}}
const wake=go;function stop(){if(raf)cancelAnimationFrame(raf);raf=0}
document.addEventListener('visibilitychange',()=>{if(!document.hidden)go()});
let ro=null,io=null;
function mount(el,opt={}){if(!boot())return false;host=el;inline=!!opt.inline;canvas.style.touchAction=inline?'pan-y':'none';canvas.setAttribute('aria-label',opt.label||'');el.prepend(canvas);if(ro){ro.disconnect();io.disconnect()}ro=new ResizeObserver(size);ro.observe(el);vis=true;io=new IntersectionObserver(e=>{vis=e[e.length-1].isIntersecting;if(vis)go()});io.observe(el);paused=false;size();return true}
return {tier:TIER,mount,load,shutdown,stop,go,
 get id(){return cur&&cur.id},get ready(){return !!cur},set hour(h){hour=h;wake()},get hour(){return hour},set onstate(f){onstate=f},label(t){if(canvas)canvas.setAttribute('aria-label',t)},
 pause(p){paused=p;if(p)stop();else go()},
 zoom(k){if(!cur)return;goal.d*=k;idle=0;lim();wake()},
 turn(a){if(!cur)return;goal.az+=a;idle=0;lim();wake()},
 look(o){Object.assign(goal,o);Object.assign(view,goal);idle=0},
 stats(){return R&&cur?{id:cur.id,tier:TIER,calls:R.info.render.calls,tris:R.info.render.triangles,geometries:R.info.memory.geometries,textures:R.info.memory.textures,px:R.getPixelRatio(),slow,mirror:Q.mirror}:null},
 snap(w,h,type='image/jpeg',q=.85){step(.016);return canvas.toDataURL(type,q)},frame:step}
})();
