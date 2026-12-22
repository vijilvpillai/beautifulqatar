/* 3D scenery and aircraft for the flight into Doha.
   City: real building outlines from OpenStreetMap (js/map/city.js) plus a few hand-made landmarks.
   Map units: 1 unit = about 11 km, so M is one metre. The aircraft is built in metres in its own scene. */
window.FLIGHT3D=(()=>{
const T=window.THREE,M=9.02e-5;
const rng=s=>()=>(s=s*16807%2147483647)/2147483647;

/* ---------- city ---------- */
const CVS=`attribute vec3 color;attribute vec2 f;varying vec3 w,N,C;varying vec2 F;void main(){w=position;N=normal;C=color;F=f;gl_Position=projectionMatrix*viewMatrix*vec4(position,1.);}`;
const CFS=`precision highp float;varying vec3 w,N,C;varying vec2 F;uniform vec3 sun,sunC,amb,haze,eye;uniform float dark,near,far;
float h(vec2 p){return fract(sin(dot(p,vec2(41.3,289.1)))*43758.5);}
float band(float x,float a,float b,float e){return smoothstep(a-e,a+e,x)-smoothstep(b-e,b+e,x);}
void main(){vec3 n=normalize(N);float y=w.y/${M},st=floor(F.y),rnd=fract(F.y);vec3 v=normalize(eye-w);float dist=length(eye-w);
 float nl=max(dot(n,sun),0.);vec3 lit=amb*(.95+.35*n.y)+sunC*nl*.95+haze*.08;vec3 c=C*lit;
 if(abs(n.y)<.5){
  float gl=step(.5,st)*step(st,1.5);                         // glass tower
  vec2 cell=vec2(gl>.5?1.6:st>1.5?3.4:3.8,gl>.5?3.9:3.4),p=vec2(F.x,y)/cell,q=fract(p),e=max(fwidth(p),vec2(.02)),id=floor(p);
  vec2 wx=gl>.5?vec2(.06,.94):st>1.5?vec2(.24,.80):vec2(.30,.70),wy=gl>.5?vec2(.20,.97):vec2(.26,.80);
  float m=band(q.x,wx.x,wx.y,min(e.x,.3))*band(q.y,wy.x,wy.y,min(e.y,.3)),mean=(wx.y-wx.x)*(wy.y-wy.x);
  m=mix(clamp(m,0.,1.),mean,smoothstep(.35,.8,max(e.x,e.y)));if(st>2.5&&st<3.5)m*=.55;
  vec3 r=reflect(-v,n);float up=clamp(r.y*1.4+.12,0.,1.);vec3 sky=mix(haze*1.02,vec3(.30,.50,.78)*(1.-dark*.85),up);
  if(r.y<0.)sky=mix(sky,vec3(.20,.24,.25)*(amb+sunC*.5),min(1.,-r.y*3.));
  float fr=.30+.70*pow(1.-max(dot(n,v),0.),3.);vec3 tint=mix(vec3(.10,.13,.15),C*.42,gl);
  vec3 g=tint*lit*.8+sky*fr*(gl>.5?.95:.55)+sunC*pow(max(dot(r,sun),0.),60.)*1.4;
  g*=.86+.28*mix(h(id+rnd*91.),.5,smoothstep(.3,.8,max(e.x,e.y)));
  g+=dark*step(.55,h(id+7.+rnd*31.))*vec3(1.,.74,.42)*.8;
  c=mix(c*(gl>.5?.92:1.),g,m);
  if(st>1.5&&st<2.5){float b=band(q.y,.0,.12,min(e.y,.2));c*=1.-.22*b*(1.-smoothstep(.4,.9,e.y));}
  c*=mix(.58,1.,smoothstep(0.,16.,y));
 }else{vec2 q=w.xz/${M};c*=.9+.2*h(floor(q/5.)+rnd*17.)*(1.-smoothstep(.5,2.5,dist));}
 c=mix(c,haze,smoothstep(near,far,dist)*.96);gl_FragColor=vec4(c,1.);}`;
const SVS=`uniform vec3 sun;varying vec3 w;void main(){vec3 p=position;p.xz-=sun.xz/max(sun.y,.2)*p.y;p.y=0.;w=p;gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}`;
const SFS=`precision highp float;varying vec3 w;uniform vec3 eye;uniform float near,far,dark;void main(){gl_FragColor=vec4(.03,.05,.09,.46*(1.-dark)*(1.-smoothstep(near,far,length(eye-w))));}`;

function city(U,X,Z){
 const P=[],N=[],C=[],F=[],I=[],col=new T.Color(),a=new T.Vector3(),b=new T.Vector3(),c=new T.Vector3();
 const vert=(x,y,z,nx,ny,nz,k,u,s)=>{P.push(x,y,z);N.push(nx,ny,nz);C.push(k.r,k.g,k.b);F.push(u,s);return P.length/3-1};
 const cap=(ring,y,k,s,up=1)=>{const o=P.length/3;ring.forEach(q=>vert(q[0],y,q[1],0,up,0,k,0,s));T.ShapeUtils.triangulateShape(ring.map(q=>new T.Vector2(q[0],-q[1])),[]).forEach(t=>I.push(o+t[0],o+t[1],o+t[2]))};
 // walls between two rings of the same length; a flat-shaded quad per side
 const band=(r0,y0,r1,y1,k,s)=>{let u=0;const n=r0.length;for(let i=0;i<n;i++){const j=(i+1)%n,p=r0[i],q=r0[j],P1=r1[i],Q1=r1[j],l=Math.hypot(q[0]-p[0],q[1]-p[1])/M;a.set(q[0]-p[0],0,q[1]-p[1]);b.set(P1[0]-p[0],y1-y0,P1[1]-p[1]);if(a.lengthSq()<1e-16){a.set(Q1[0]-P1[0],0,Q1[1]-P1[1])}c.crossVectors(a,b).normalize();
   const o=vert(p[0],y0,p[1],c.x,c.y,c.z,k,u,s);vert(q[0],y0,q[1],c.x,c.y,c.z,k,u+l,s);vert(Q1[0],y1,Q1[1],c.x,c.y,c.z,k,u+l,s);vert(P1[0],y1,P1[1],c.x,c.y,c.z,k,u,s);I.push(o,o+1,o+2,o,o+2,o+3);u+=l}};
 const scale=(r,k,t=0)=>{let x=0,z=0;r.forEach(q=>{x+=q[0]/r.length;z+=q[1]/r.length});const cs=Math.cos(t),sn=Math.sin(t);return r.map(q=>{const dx=(q[0]-x)*k,dz=(q[1]-z)*k;return [x+dx*cs-dz*sn,z+dx*sn+dz*cs]})};
 const near=(x,z,lo,la,m)=>Math.hypot(x-X(lo),z-Z(la))<m*M;
 const SAND=['#d8bd94','#cfa67b','#e2cca8','#c8966f','#dcc3a0'],LOW=['#d9cbb4','#cdbca2','#e4dccd','#bfae97','#d3c6b6'],GLASS=['#7f9db0','#8fa3a8','#5f8198','#a3a79f','#6d8fa0','#93866f'],LUS=['#e3ddd2','#cfd3d4','#d9cfbd'],MET=['#cdd3d8','#bfc7cd'],TILE=['#a85f43','#b56c4b','#9c5a42'];
 const tone=(l,r)=>new T.Color(l[r*l.length|0]);

 const raw=atob(window.CITY),B=new Uint8Array(raw.length);for(let i=0;i<raw.length;i++)B[i]=raw.charCodeAt(i);const D=new DataView(B.buffer);
 for(let i=0,id=1;i<B.length;id++){const base=D.getUint16(i,true)/10*M,hm=D.getUint16(i+2,true)/10,st=B[i+4],n=B[i+5];i+=6;const r=[];for(let k=0;k<n;k++,i+=4)r.push([X(51.39+D.getUint16(i,true)/65535*.25),Z(25.23+D.getUint16(i+2,true)/65535*.225)]);
  const rn=(Math.sin(id*127.1)*43758.5%1+1)%1,h=hm*M,s=(st===4?0:st)+Math.min(.98,rn),[x,z]=r[0],pal=st===1?GLASS:st===2?SAND:st===3?MET:st===4?LUS:LOW,k=tone(pal,rn);
  if(hm>150&&near(x,z,51.52797,25.3193,90)){const R=[0,.12,.25,.4,.55,.7,.85,1].map(q=>[scale(r,1.08-.3*Math.sin(Math.min(1,q/.62)*1.571)+(q>.62?(q-.62)*.35:0)),h*q]);for(let q=1;q<R.length;q++)band(R[q-1][0],R[q-1][1],R[q][0],R[q][1],k,s);cap(R[7][0],h,k,s);continue} // Tornado Tower
  if(st===2&&hm>=60){ // The Pearl: sand towers with a stepped crown and a tiled hip roof
   const r1=scale(r,.84),r2=scale(r,.7),r3=scale(r,.16),t=tone(TILE,rn);band(r,base,r,h*.86,k,s);cap(r,h*.86,k,s);band(r1,h*.86,r1,h*.95,k,s);cap(r1,h*.95,k,s);band(r2,h*.95,r3,h*.95+9*M,t,5.5);cap(r3,h*.95+9*M,t,s);continue}
  if(st===1&&hm>90&&n<=12){ // office towers: glass shaft, plant room on top
   const r1=scale(r,.72);band(r,base,r,h*.965,k,s);cap(r,h*.965,k,s);band(r1,h*.965,r1,h,k,s);cap(r1,h,k,s);if(rn>.72){const r2=scale(r,.035);band(r2,h,r2,h+26*M,k,3.1)}continue}
  band(r,base,r,h,k,s);cap(r,h,st===2&&hm<16?tone(TILE,rn).lerp(k,rn>.45?.75:.1):col.copy(k).lerp(cb,.12),s)}

 /* landmarks modelled by hand, in metres around a point */
 const at=(lo,la)=>(x,z)=>[X(lo)+x*M,Z(la)+z*M],ringOf=(n,rx,rz,t=0,sq=0)=>Array.from({length:n},(_,i)=>{const q=i/n*Math.PI*2+t,cs=Math.cos(q),sn=Math.sin(q),e=sq?Math.pow(Math.pow(Math.abs(cs),sq)+Math.pow(Math.abs(sn),sq),-1/sq):1;return [cs*rx*e,sn*rz*e]});
 const stack=(lo,la,rings,k,s,close=true)=>{const p=at(lo,la),R=rings.map(([y,r])=>[y*M,r.map(q=>p(q[0],q[1]))]);for(let i=1;i<R.length;i++)band(R[i-1][1],R[i-1][0],R[i][1],R[i][0],Array.isArray(k)?k[i-1]:k,Array.isArray(s)?s[i-1]:s);if(close)cap(R[R.length-1][1],R[R.length-1][0],Array.isArray(k)?k[k.length-1]:k,0)};
 const cl=h=>new T.Color(h);
 // Doha Tower: dome and needle on the round shaft
 stack(51.52835,25.31744,[[204,ringOf(24,22,22)],[214,ringOf(24,20,20)],[222,ringOf(24,14,14)],[228,ringOf(24,6,6)],[231,ringOf(24,1.2,1.2)],[252,ringOf(24,.4,.4)]],cl('#9aa3a4'),3.3);
 // Katara Towers, Lusail: two crescents that open like crossed swords
 for(const sd of [-1,1]){const p=at(51.5310,25.3890),R=[];for(let i=0;i<=26;i++){const u=i/26,t=.12+u*2.62,wd=(40*(1-u)+9)*.5,dp=(44*(1-u*.72))*.5,ox=Math.sin(t),oy=-Math.cos(t);const mk=(o,z)=>{const r=104+o;return [sd*(r*ox+4),104+r*oy,z]};R.push([mk(wd,-dp*.6),mk(wd,dp*.6),mk(wd*.2,dp),mk(-wd,dp*.55),mk(-wd,-dp*.55),mk(wd*.2,-dp)])}
  const k=cl('#b9b3a4');for(let i=1;i<R.length;i++)for(let j=0;j<6;j++){const q=[R[i-1][j],R[i-1][(j+1)%6],R[i][(j+1)%6],R[i][j]].map(v=>{const g=p(v[2],v[0]);return new T.Vector3(g[0],Math.max(0,v[1])*M,g[1])});a.subVectors(q[1],q[0]);b.subVectors(q[3],q[0]);c.crossVectors(a,b).normalize();const mid=q[0].clone().add(q[2]).multiplyScalar(.5),ctr=p(0,sd*104*Math.sin(.12+(i-.5)/26*2.62));if(c.x*(mid.x-ctr[0])+c.z*(mid.z-ctr[1])<0)c.negate();const o=vert(q[0].x,q[0].y,q[0].z,c.x,c.y,c.z,k,0,1.4);[[1,7],[2,7],[3,0]].forEach(([m,u])=>vert(q[m].x,q[m].y,q[m].z,c.x,c.y,c.z,k,u,1.4));I.push(o,o+1,o+2,o,o+2,o+3)}}
 // Lusail Stadium: a golden bowl
 stack(51.4904,25.4209,[[0,ringOf(48,128,128)],[22,ringOf(48,146,146)],[48,ringOf(48,155,155)],[74,ringOf(48,149,149)],[70,ringOf(48,86,86)],[40,ringOf(48,84,84)],[2,ringOf(48,58,46)]],[cl('#c59a4e'),cl('#cfa75c'),cl('#d8b46c'),cl('#ece7dc'),cl('#6b5a45'),cl('#6d3a3f'),cl('#4c8a3c')],[4.2,4.2,4.2,5.2,5.2,5.2]);
 // Al Bayt Stadium: a black-striped tent
 stack(51.4881,25.6522,[[0,ringOf(40,196,158,.2,4)],[22,ringOf(40,176,140,.2,4)],[42,ringOf(40,120,92,.2,4)],[47,ringOf(40,64,46,.2,4)],[6,ringOf(40,60,40,.2,4)]],[cl('#e9e0cd'),cl('#4b3a34'),cl('#efe8d9'),cl('#75614f'),cl('#4c8a3c')],5.4);
 // Museum of Islamic Art: turned stone cubes stepping up to an octagon
 stack(51.5392,25.2953,[[0,ringOf(4,46,46)],[16,ringOf(4,46,46)]],cl('#e6dcc6'),5.1);stack(51.5392,25.2953,[[16,ringOf(4,35,35,.785)],[29,ringOf(4,35,35,.785)]],cl('#ede4d0'),5.1);stack(51.5392,25.2953,[[29,ringOf(8,22,22,.39)],[41,ringOf(8,22,22,.39)],[50,ringOf(8,13,13,.39)]],cl('#e6dcc6'),5.1);
 // yachts in the Porto Arabia marina
 {const g=rng(41),k=cl('#f7f7f4'),d=cl('#51606c');for(let i=0;i<260;i++){const t=g()*6.283,rr=205+Math.floor(g()*7)*31;if(t>.95&&t<1.75)continue;const L=9+g()*g()*22,wd=L*.27,p=at(51.5440,25.3695),yaw=t+(i%2?0:Math.PI)+1.571,cs=Math.cos(yaw),sn=Math.sin(yaw),cx=Math.cos(t)*rr,cz=Math.sin(t)*rr,mk=(l,w0,w1)=>[[-l,-w0],[l*.45,-w1],[l,0],[l*.45,w1],[-l,w0]].map(([x,z])=>p(cx+x*cs-z*sn,cz+x*sn+z*cs));
  const h0=mk(L/2,wd*.42,wd*.5),h1=mk(L*.24,wd*.32,wd*.34);band(h0,0,h0,L*.1*M,k,5.1);cap(h0,L*.1*M,k,5.1);band(h1,L*.1*M,h1,L*.19*M,d,5.1);cap(h1,L*.19*M,k,5.1)}}

 const G=new T.BufferGeometry();G.setAttribute('position',new T.Float32BufferAttribute(P,3));G.setAttribute('normal',new T.Float32BufferAttribute(N,3));G.setAttribute('color',new T.Float32BufferAttribute(C,3));G.setAttribute('f',new T.Float32BufferAttribute(F,2));G.setIndex(I);
 const o={uniforms:U,transparent:true,side:T.DoubleSide,extensions:{derivatives:true}};
 const m=new T.Mesh(G,new T.ShaderMaterial({...o,vertexShader:CVS,fragmentShader:CFS})),s=new T.Mesh(G,new T.ShaderMaterial({...o,vertexShader:SVS,fragmentShader:SFS,depthTest:false,depthWrite:false,stencilWrite:true,stencilRef:0,stencilFunc:T.EqualStencilFunc,stencilZPass:T.IncrementStencilOp}));
 m.renderOrder=13;s.renderOrder=8;m.frustumCulled=s.frustumCulled=false;const g=new T.Group();g.add(s,m);return g}
const cb=T&&new T.Color('#ffffff');

/* ---------- aircraft ---------- in metres: nose towards -z, right wing towards +x */
const LEN=66.8,R0=2.98;
function skin(){const c=document.createElement('canvas');c.width=4096;c.height=1024;const g=c.getContext('2d'),px=4096/LEN,rad=1024/6.28318;
 let q=g.createLinearGradient(0,0,0,1024);[[0,'#f4f5f6'],[.3,'#eceef0'],[.4,'#c4c8ce'],[.5,'#b3b8bf'],[.6,'#c4c8ce'],[.7,'#eceef0'],[1,'#f4f5f6']].forEach(([o,k])=>q.addColorStop(o,k));g.fillStyle=q;g.fillRect(0,0,4096,1024);
 g.strokeStyle='#8a919b30';g.lineWidth=1.5;for(let s=5;s<64;s+=5.2){g.beginPath();g.moveTo(s*px,0);g.lineTo(s*px,1024);g.stroke()}for(const y of [120,300,724,904]){g.beginPath();g.moveTo(0,y);g.lineTo(4096,y);g.stroke()}
 for(const side of [0,1]){g.save();if(side){g.translate(4096,1024);g.rotate(Math.PI)}const at=s=>side?4096-s*px:s*px;
  // windows and doors
  const wy=1.40*rad;for(let s=8.6;s<57;s+=.64){if([[11.2,12.6],[22.6,24],[41.2,42.6],[54.6,56]].some(d=>s>d[0]-.35&&s<d[1]+.35))continue;g.fillStyle='#aab0b8';g.beginPath();g.ellipse(at(s),wy,11,16,0,0,7);g.fill();g.fillStyle='#1b2430';g.beginPath();g.ellipse(at(s),wy,8.5,13,0,0,7);g.fill()}
  g.strokeStyle='#7d8590';g.lineWidth=3;for(const s of [11.9,23.3,41.9,55.3]){g.strokeRect(at(s)-31,wy-52,62,118);g.fillStyle='#1b2430';g.fillRect(at(s)-7,wy-14,14,20)}
  // titles
  g.fillStyle='#6b1233';g.textBaseline='middle';g.textAlign='center';g.font='700 200px Georgia,"Times New Roman",serif';const wd=1180;g.save();g.translate(at(24),.80*rad);const tx='QATAR',ws=[...tx].map(l=>g.measureText(l).width),sum=ws.reduce((a,b)=>a+b),gap=(wd-sum)/4;let x=-wd/2;[...tx].forEach((l,i)=>{g.fillText(l,x+ws[i]/2,0);x+=ws[i]+gap});g.restore();
  g.font='700 130px "Reem Kufi","Geeza Pro",serif';g.fillText('القطرية',at(39.5),.80*rad);
  // cockpit glazing
  g.fillStyle='#10151c';g.beginPath();const w=[[2.0,.02],[2.35,.62],[3.1,1.02],[4.5,1.10],[5.2,.92],[4.3,.62],[3.3,.02]];w.forEach(([s,a],i)=>g[i?'lineTo':'moveTo'](at(s),a*rad));g.closePath();g.fill();g.strokeStyle='#cfd4da';g.lineWidth=5;[[2.4,.6,3.8,.42],[3.2,1.0,4.2,.64]].forEach(([a,b,d,e])=>{g.beginPath();g.moveTo(at(a),b*rad);g.lineTo(at(d),e*rad);g.stroke()});
  g.restore()}
 const t=new T.CanvasTexture(c);t.anisotropy=8;return t}
function finArt(){const c=document.createElement('canvas');c.width=c.height=512;const g=c.getContext('2d');g.fillStyle='#6b1233';g.fillRect(0,0,512,512);
 g.strokeStyle='#e8e4e2';g.lineCap='round';[[34,0],[22,64]].forEach(([w,d])=>{g.lineWidth=w;g.beginPath();g.moveTo(120+d,512);g.bezierCurveTo(250+d,400,330+d,250,250+d*1.2,60+d*.6);g.stroke()});return new T.CanvasTexture(c)}
function skyMap(R){const c=document.createElement('canvas');c.width=512;c.height=256;const g=c.getContext('2d'),q=g.createLinearGradient(0,0,0,256);[[0,'#3f78bd'],[.35,'#8db8dc'],[.5,'#f0e9dc'],[.53,'#a79a84'],[1,'#4a6664']].forEach(([o,k])=>q.addColorStop(o,k));g.fillStyle=q;g.fillRect(0,0,512,256);const t=new T.CanvasTexture(c);t.mapping=T.EquirectangularReflectionMapping;const p=new T.PMREMGenerator(R),e=p.fromEquirectangular(t).texture;t.dispose();return e}
// skin stretched over a row of cross-sections
function loft(S,uv){const n=S[0].length,p=[],t=[],ix=[];S.forEach((r,i)=>r.forEach((v,j)=>{p.push(v[0],v[1],v[2]);const q=uv?uv(i,j,v):[0,0];t.push(q[0],q[1])}));for(let i=1;i<S.length;i++)for(let j=1;j<n;j++){const a=(i-1)*n+j-1,b=i*n+j-1;ix.push(a,b,a+1,b,b+1,a+1)}const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(p,3));g.setAttribute('uv',new T.Float32BufferAttribute(t,2));g.setIndex(ix);g.computeVertexNormals();
 const N=g.attributes.normal;let d=0;S.forEach((r,i)=>{let cx=0,cy=0;r.forEach(v=>{cx+=v[0]/n;cy+=v[1]/n});r.forEach((v,j)=>{d+=N.getX(i*n+j)*(v[0]-cx)+N.getY(i*n+j)*(v[1]-cy)})});if(d<0){for(let i=0;i<ix.length;i+=3)[ix[i],ix[i+1]]=[ix[i+1],ix[i]];g.setIndex(ix);g.computeVertexNormals()}return g}
// closed wing section: leading edge at (x,y,z), chord c, thickness th
const foil=(c,th,cam=.02)=>{const o=[];for(let i=0;i<=28;i++){const u=i/14-1,x=.5-.5*Math.cos(Math.abs(u)*Math.PI),t=5*th*(.2969*Math.sqrt(x)-.126*x-.3516*x*x+.2843*x*x*x-.1036*x*x*x*x);o.push([x*c,(Math.sign(u)*t+cam*4*x*(1-x))*c])}return o.reverse()};

function jet(R){
 const sc=new T.Scene(),g=new T.Group(),env=skyMap(R),z=s=>s-33,mat=(c,r=.35,m=0,o={})=>new T.MeshStandardMaterial({color:c,roughness:r,metalness:m,envMap:env,envMapIntensity:.4,side:T.DoubleSide,...o});
 const add=(geo,m,p=g)=>{const q=new T.Mesh(geo,m);q.castShadow=q.receiveShadow=true;p.add(q);return q};sc.add(g);
 const sections=[];const NS=48;for(let i=0;i<=90;i++){const u=i/90,s=u<.35?10*Math.pow(u/.35,1.7):u<.6?10+(u-.35)/.25*33:43+(u-.6)/.4*23.8;let r=R0,cy=0;if(s<10){const k=1-s/10;r=R0*Math.pow(Math.max(0,1-Math.pow(k,2.25)),.62);cy=-.95*Math.pow(k,1.8)}else if(s>43){const k=(s-43)/23.8;r=R0*(1-.9*Math.pow(k,1.75));cy=2.15*Math.pow(k,1.75)}const a=[];for(let j=0;j<=NS;j++){const t=j/NS*Math.PI*2;a.push([-Math.sin(t)*r,cy+Math.cos(t)*r*1.02,z(s)])}sections.push(a)}
 add(loft(sections,(i,j,v)=>[(v[2]+33)/LEN,1-j/NS]),mat('#ffffff',.3,0,{map:skin()}));
 {const f=[];[[17,.2],[20,1],[26,1.25],[36,1.25],[40,1],[44,.2]].forEach(([s,k])=>{const a=[];for(let j=0;j<=20;j++){const t=j/20*Math.PI;a.push([-Math.cos(t)*3.5*Math.min(1,k),-1.55-Math.sin(t)*1.75*k,z(s)])}f.push(a)});add(loft(f),mat('#b9bec5',.4))} // wing-root fairing
 const wingM=mat('#c9ced4',.38,.1),dkM=mat('#30353c',.6,.3),metM=mat('#d9dde2',.18,.9),redM=mat('#6b1233',.35);
 const wing=[[0,20,14.5,-1.75,.13],[2.6,21,13.4,-1.7,.13],[6.5,23.8,10.8,-1.25,.115],[10.5,26.6,8.7,-.75,.105],[17,31.1,6.7,.25,.1],[24,36,4.75,1.65,.095],[28.6,39.2,3.4,2.85,.09],[30.6,41,2.5,3.6,.085],[31.8,42.6,1.7,4.35,.08],[32.4,44.2,.75,5.1,.08]];
 const span=(rows,sd,m,p)=>add(loft(rows.map(([x,s,c,y,t])=>foil(c,t).map(q=>[sd*x,y+q[1],z(s)+q[0]]))),m,p);
 const flaps=new T.Group(),gear=new T.Group();g.add(flaps,gear);const fans=[];
 const fanT=(()=>{const c=document.createElement('canvas');c.width=c.height=256;const k=c.getContext('2d');k.translate(128,128);k.fillStyle='#14171c';k.fillRect(-128,-128,256,256);for(let i=0;i<22;i++){k.rotate(Math.PI/11);const q=k.createLinearGradient(0,-10,0,14);q.addColorStop(0,'#5b636d');q.addColorStop(1,'#1a1e24');k.fillStyle=q;k.beginPath();k.moveTo(26,-4);k.quadraticCurveTo(80,-22,126,-6);k.lineTo(126,12);k.quadraticCurveTo(80,2,26,5);k.fill()}k.fillStyle='#2b3037';k.beginPath();k.arc(0,0,36,0,7);k.fill();k.strokeStyle='#e9e9e9';k.lineWidth=5;k.beginPath();k.arc(5,0,16,0,4.4);k.stroke();return new T.CanvasTexture(c)})();
 for(const sd of [-1,1]){span(wing,sd,wingM);
  // flaps set for landing
  [[[3.6,33.4,3.1,-2.35,.12],[9.8,34.6,2.3,-1.55,.12]],[[11.2,34.8,2.1,-1.3,.12],[20.5,37.3,1.5,.35,.12]]].forEach(f=>add(loft(f.map(([x,s,c,y,t])=>foil(c,t).map(q=>[sd*x,y+q[1]*.8-q[0]*.52,z(s)+q[0]*.86]))),wingM,flaps));
  for(const [x,s,y] of [[7,31,-2],[13.5,33.2,-.75],[19,36,.1]]){const q=add(new T.SphereGeometry(1,14,10),wingM);q.scale.set(.32,.42,2.5);q.position.set(sd*x,y,z(s)+1.6)}
  // engine
  const e=new T.Group();e.position.set(sd*10.5,-2.95,z(22.6));g.add(e);const la=(pts,m)=>{const q=add(new T.LatheGeometry(pts.map(p=>new T.Vector2(p[0],p[1])),44).rotateX(Math.PI/2),m,e);return q};
  la([[1.62,.28],[1.68,.06],[1.78,0],[1.9,.08],[1.98,.3]],metM);la([[1.98,.3],[2.1,1.1],[2.12,2.3],[1.98,3.7],[1.7,5.1],[1.62,5.12]],mat('#dfe2e6',.28));la([[1.62,5.12],[1.5,3.8]],dkM);la([[1.62,.28],[1.56,1.4]],mat('#8d949d',.5,.4));la([[1.28,4.2],[1.15,5.6],[.82,6.7]],mat('#8f8a86',.35,.85));la([[.62,6],[.5,7],[0,8]],mat('#5b5652',.4,.85));
  const fan=add(new T.CircleGeometry(1.58,40).rotateY(Math.PI),new T.MeshStandardMaterial({map:fanT,roughness:.5,metalness:.4,envMap:env}),e);fan.position.z=1.35;fan.castShadow=false;fans.push(fan);const spin=add(new T.ConeGeometry(.45,.75,20).rotateX(-Math.PI/2),dkM,e);spin.position.z=1;
  add(loft([[0,2.2,.42],[1.25,2.5,.42],[2.1,4.6,.4]].map(([y,s,w])=>[[-w,y+1.7,s],[0,y+1.7,s-1.2],[w,y+1.7,s],[w,y+1.7,s+4.6],[0,y+1.7,s+6],[-w,y+1.7,s+4.6],[-w,y+1.7,s]])),wingM,e); // pylon
  span([[.3,56.6,7,2.35,.1],[1.4,57.4,6.3,2.4,.1],[9.4,63.3,2.4,3.05,.09],[9.9,64.2,1.3,3.1,.09]],sd,wingM);
  // main gear
  const leg=add(new T.CylinderGeometry(.2,.24,3.9,10),metM,gear);leg.position.set(sd*5.3,-3.7,z(35.4));for(const a of [-1,1])for(const b of [-1,1]){const w=add(new T.CylinderGeometry(.7,.7,.5,20).rotateZ(Math.PI/2),dkM,gear);w.position.set(sd*5.3+a*.75,-5.7,z(35.4)+b*.95)}}
 {const f=[[2.2,49.6,11.2,.09],[4,52.6,9.3,.09],[7.5,56.2,6.9,.09],[11.4,60.2,4.1,.085],[11.9,61.1,2.9,.08]].map(([y,s,c,t])=>foil(c,t,0).map(q=>[q[1],y,z(s)+q[0]]));add(loft(f,(i,j,v)=>[(v[2]-z(49.6))/15,(v[1]-2)/10]),mat('#ffffff',.32,0,{map:finArt()}))}
 {const l=add(new T.CylinderGeometry(.13,.16,3,10),metM,gear);l.position.set(0,-4.2,z(6.6));for(const a of [-1,1]){const w=add(new T.CylinderGeometry(.55,.55,.35,18).rotateZ(Math.PI/2),dkM,gear);w.position.set(a*.34,-5.85,z(6.6))}}
 // lights
 const glowT=(()=>{const c=document.createElement('canvas');c.width=c.height=64;const k=c.getContext('2d'),q=k.createRadialGradient(32,32,0,32,32,32);q.addColorStop(0,'#fff');q.addColorStop(.2,'#ffffffb0');q.addColorStop(1,'#fff0');k.fillStyle=q;k.fillRect(0,0,64,64);return new T.CanvasTexture(c)})(),lamp=(c,x,y,s,k)=>{const q=new T.Sprite(new T.SpriteMaterial({map:glowT,color:c,transparent:true,blending:T.AdditiveBlending,depthWrite:false}));q.position.set(x,y,z(s));q.scale.setScalar(k);g.add(q);return q};
 const strobe=[lamp('#fff',-32.5,5.1,44.4,3.4),lamp('#fff',32.5,5.1,44.4,3.4)],beacon=[lamp('#ff3020',0,3.4,27,1.8),lamp('#ff3020',0,-3.7,30,1.8)],land=[lamp('#fff3d8',-3.4,-1.6,21.4,4.4),lamp('#fff3d8',3.4,-1.6,21.4,4.4)];lamp('#ff2a20',-32.2,4.6,43,1);lamp('#30ff70',32.2,4.6,43,1);
 const sun=new T.DirectionalLight('#fff',1),hem=new T.HemisphereLight('#fff','#c9b28e',1);sun.castShadow=true;sun.shadow.mapSize.set(2048,2048);Object.assign(sun.shadow.camera,{left:-40,right:40,top:40,bottom:-40,near:10,far:190});sun.shadow.normalBias=.25;sun.shadow.bias=-.002;sc.add(sun,sun.target,hem);
 const cam=new T.PerspectiveCamera(42,1,1,900);
 // soft shadow on the runway
 const shC=document.createElement('canvas');shC.width=shC.height=256;{const k=shC.getContext('2d');k.filter='blur(3px)';k.fillStyle='#000';k.fillRect(121,4,14,246);k.beginPath();k.moveTo(128,78);k.lineTo(252,166);k.lineTo(252,172);k.lineTo(128,130);k.lineTo(4,172);k.lineTo(4,166);k.fill();k.beginPath();k.moveTo(128,212);k.lineTo(166,240);k.lineTo(166,248);k.lineTo(128,238);k.lineTo(90,248);k.lineTo(90,240);k.fill()}
 const shadow=new T.Mesh(new T.PlaneGeometry(67*M,67*M).rotateX(-Math.PI/2),new T.MeshBasicMaterial({map:new T.CanvasTexture(shC),transparent:true,depthTest:false,depthWrite:false,opacity:.5}));shadow.renderOrder=9;shadow.visible=false;
 return {sc,g,cam,shadow,
  draw(main,vp,U,t,alt,landed){const l=1-U.dark.value;cam.fov=main.fov;cam.aspect=main.aspect;cam.view=main.view;cam.position.copy(main.position).sub(vp).divideScalar(M);cam.quaternion.copy(main.quaternion);cam.updateProjectionMatrix();
   const s=U.sunC.value,a=U.amb.value;sun.color.setRGB(s.x,s.y,s.z);sun.intensity=1.05;sun.position.copy(U.sun.value).multiplyScalar(100);hem.color.setRGB(a.x,a.y,a.z);hem.intensity=.7;hem.groundColor.setRGB(a.x*.75+s.x*.16,a.y*.7+s.y*.13,a.z*.62+s.z*.09);
   gear.visible=alt<.075;flaps.visible=alt<.16;fans.forEach(f=>f.rotation.z=t*.031);const on=t%1300<70||t%1300>160&&t%1300<220;strobe.forEach(q=>q.visible=on);beacon.forEach(q=>q.visible=t%1100<140);land.forEach(q=>q.visible=alt<.075);
   const k=R.autoClear;R.shadowMap.enabled=true;R.shadowMap.type=T.PCFSoftShadowMap;R.autoClear=false;R.clearDepth();R.render(sc,cam);R.autoClear=k}}}
return {M,city,jet}})();
