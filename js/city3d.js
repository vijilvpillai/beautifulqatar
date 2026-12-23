/* The 3D city: buildings, landmarks, airport, roads, traffic, palms and boats.
   Outlines, roads and runways are real (OpenStreetMap: js/map/city.js, js/map/ground.js). Landmarks are modelled
   by hand from their published heights and shapes. Map units: 1 unit = about 11 km, so M is one metre. */
window.CITY3D=(()=>{
const T=window.THREE,M=9.02e-5,TAU=Math.PI*2;
const rng=s=>()=>(s=s*16807%2147483647)/2147483647;

/* ---------- materials ---------- */
// facade styles, kept in the whole part of attribute f.y; the fraction is a random number for the building
const LOW=0,GLASS=1,PUNCHED=2,METAL=3,LUSAIL=4,SOLID=5,LATTICE=6,DIAGRID=7,RIBBON=8,FINS=9,GOLD=10,TERMINAL=12,ROOF=13;
const SZ=innerWidth<700?2048:4096;
const SHADOW=`uniform sampler2D sm;uniform mat4 smM;uniform float smOn;
float unp(vec4 v){return dot(v,vec4(1.,1./255.,1./65025.,1./16581375.));}
float shade(vec3 p){if(smOn<.5)return 1.;vec3 s=(smM*vec4(p,1.)).xyz*.5+.5;if(s.x<.01||s.y<.01||s.x>.99||s.y>.99||s.z>1.)return 1.;
 float a=0.;for(int i=0;i<4;i++){vec2 o=vec2(i==0||i==2?-.5:.5,i<2?-.5:.5)/${SZ}.*.9;a+=step(s.z-.0012,unp(texture2D(sm,s.xy+o)));}
 vec2 e=min(s.xy,1.-s.xy);return mix(1.,a*.25,smoothstep(.01,.06,min(e.x,e.y)));}`;
const TONE=`vec3 tone(vec3 c){c*=1.06;vec3 m=min(c,1.);c=mix(c,m*m*(3.-2.*m),.24);return min(c,vec3(.72)+(1.-exp(-max(c-.72,0.)*2.2))*.27);}
vec3 air(vec3 c,vec3 w,vec3 eye,vec3 sun,vec3 haze,vec3 sunC,float near,float far){vec3 d=w-eye;float l=length(d),k=smoothstep(near,far,l)*.96;k=max(k,1.-exp(-l*l/(far*far)*2.2));vec3 h=haze+sunC*.22*pow(max(dot(d/l,sun),0.),8.);return mix(c,h,min(k,.985));}`;
const CVS=`attribute vec3 color;attribute vec2 f;varying vec3 w,N,C;varying vec2 F;void main(){w=position;N=normal;C=color;F=f;gl_Position=projectionMatrix*viewMatrix*vec4(position,1.);}`;
const CFS=`precision highp float;varying vec3 w,N,C;varying vec2 F;uniform vec3 sun,sunC,amb,haze,eye;uniform float dark,near,far;${SHADOW}${TONE}
float h(vec2 p){return fract(sin(dot(p,vec2(41.3,289.1)))*43758.5);}
float band(float x,float a,float b,float e){return smoothstep(a-e,a+e,x)-smoothstep(b-e,b+e,x);}
float bar(float x,float wd,float e){x=abs(fract(x)-.5);return 1.-smoothstep(wd-e,wd+e,.5-x);}
vec3 mirror(vec3 r,vec3 sky0){ // what glass sees: sky, the haze line, other towers, then the ground
 float up=clamp(r.y*1.5+.06,0.,1.);vec3 s=mix(haze*1.03,sky0,pow(up,.7));float a=atan(r.x,r.z)*9.,sk=.03+.16*h(vec2(floor(a),3.))*h(vec2(floor(a*.37),8.));
 s=mix(s,haze*.45+vec3(.03,.05,.07),(1.-smoothstep(sk-.012,sk+.012,r.y))*.6);return mix(s,vec3(.21,.22,.20)*(amb+sunC*.6),smoothstep(.0,.35,-r.y));}
void main(){vec3 v=normalize(eye-w),n=normalize(N);if(dot(n,v)<0.)n=-n;float y=w.y/${M},st=floor(F.y+.0001),rnd=fract(F.y),dist=length(eye-w);
 float nl=max(dot(n,sun),0.);if(nl>0.)nl*=shade(w+n*${M}*1.2);
 float ao=mix(.55,1.,smoothstep(0.,22.,y));vec3 am=amb*(.78+.38*n.y)*ao+haze*.10+sunC*vec3(.62,.54,.42)*.16*(1.-n.y)*ao;
 vec3 lit=am+sunC*nl*1.18,c=C*lit,sky0=mix(vec3(.26,.46,.76),vec3(.02,.03,.08),dark);
 vec3 r=reflect(-v,n);float fz=pow(1.-max(dot(n,v),0.),4.),spec=pow(max(dot(r,sun),0.),220.)*4.+pow(max(dot(r,sun),0.),24.)*.35;spec*=step(.001,nl);
 vec2 p,q,e,id;float side=step(abs(n.y),.62);
 if(st==${LOW}.||st==${PUNCHED}.||st==${LUSAIL}.||st==${METAL}.){
  if(side>.5){bool pearl=st==${PUNCHED}.;vec2 cell=pearl?vec2(3.3,3.3):st==${LUSAIL}.?vec2(2.7,3.7):st==${METAL}.?vec2(6.,5.):vec2(3.8,3.4);p=vec2(F.x,y)/cell;q=fract(p);id=floor(p);e=max(fwidth(p),vec2(.015));
   bool balc=pearl&&mod(id.x+floor(rnd*5.),4.)<1.5&&y>14.;vec2 wx=balc?vec2(.04,.96):st==${LUSAIL}.?vec2(.12,.88):vec2(.27,.73),wy=balc?vec2(.30,.94):vec2(.24,.84);
   float m=band(q.x,wx.x,wx.y,min(e.x,.3))*band(q.y,wy.x,wy.y,min(e.y,.3)),far1=smoothstep(.35,.9,max(e.x,e.y));m=mix(clamp(m,0.,1.),(wx.y-wx.x)*(wy.y-wy.x),far1);if(st==${METAL}.)m*=.35;
   float deep=balc?.45:1.;vec3 g=vec3(.055,.07,.085)*lit*deep+mirror(r,sky0)*(.16+.75*fz)*deep+sunC*spec*.5*deep;
   float up=smoothstep(wy.y-.22,wy.y,q.y)*(1.-far1);g*=1.-.45*up;                                   // shadow of the window head
   float curt=step(.62,h(id+rnd*57.))*(1.-far1);g=mix(g,vec3(.62,.58,.5)*lit*.55,curt*.55);
   g+=dark*mix(step(.52,h(id+7.+rnd*31.)),.42,far1)*vec3(1.,.72,.40)*.85;
   c*=1.-.16*(1.-smoothstep(.02,.02+e.y*1.5,abs(q.y-.06)))*(1.-far1);c*=.95+.09*h(vec2(id.y,rnd*9.));c=mix(c,g,m);}
  else{vec2 z=w.xz/${M};c*=.9+.16*h(floor(z/6.)+rnd*17.)*(1.-smoothstep(.4,2.,dist));}
 }else if(st==${GLASS}.||st==${RIBBON}.||st==${FINS}.||st==${TERMINAL}.){
  if(side>.5){vec2 cell=st==${TERMINAL}.?vec2(3.2,3.6):vec2(1.5,3.95);p=vec2(F.x,y)/cell;q=fract(p);id=floor(p);e=max(fwidth(p),vec2(.01));float f1=smoothstep(.4,1.,e.x),f2=smoothstep(.4,1.,e.y);
   vec3 tint=C*vec3(.38,.43,.46);
   // panes lean a hair out of true, which breaks up the reflections as on a real curtain wall
   vec2 j=(vec2(h(id+rnd*91.),h(id+rnd*37.+4.))-.5)*.022*(1.-max(f1,f2));vec3 r2=normalize(r+vec3(j.x,j.y,-j.x));
   float fr=.34+.62*fz;vec3 g=tint*lit*.75+mirror(r2,sky0)*fr*mix(vec3(1.),C*1.5,.55)+sunC*(pow(max(dot(r2,sun),0.),260.)*6.+pow(max(dot(r2,sun),0.),20.)*.3)*step(.001,nl);
   float blind=step(.78,h(id*vec2(.5,1.)+rnd*13.));g=mix(g,g*.7+vec3(.30,.29,.27)*lit*.4,blind*.5*(1.-max(f1,f2)));
   g+=dark*mix(step(.5,h(floor(id*vec2(.34,1.))+7.+rnd*31.)),.42,smoothstep(.12,.5,max(e.x*.34,e.y)))*vec3(1.,.80,.52)*.7*(st==${TERMINAL}.?1.3:1.);
   float sp=mix(band(q.y,-.2,.20,min(e.y,.3)),.2,f2),mu=mix(bar(p.x,.045,min(e.x,.2)),.09,f1);
   c=mix(g,mix(tint*1.5,C,.35)*lit*.62+mirror(r,sky0)*.12,sp*(st==${TERMINAL}.?.3:.72));c=mix(c,C*lit*.55,mu*.6);
   if(st==${RIBBON}.){float s=mix(band(q.y,-.2,.36,min(e.y,.3)),.36,f2);c=mix(c,vec3(.80,.79,.75)*lit*.86,s);c*=1.-.35*(band(q.y,.34,.48,min(e.y,.2)))*(1.-f2);}
   if(st==${FINS}.){float x=F.x/3.,ex=fwidth(x);float k=mix(bar(x,.12,min(ex,.2)),.24,smoothstep(.4,1.,ex));c=mix(c,vec3(.76,.77,.76)*lit*.85,k);}
   float mech=step(.985,fract(id.y/22.+rnd));c=mix(c,C*lit*.32,mech*.7);}
  else c=vec3(.52,.51,.48)*lit*(.85+.2*h(floor(w.xz/${M}/3.)+rnd*17.));
 }else if(st==${LATTICE}.){ // Doha Tower: aluminium mashrabiya over glass, denser on the south side
  p=vec2(F.x/3.2,y/3.2);e=max(fwidth(p),vec2(.01));float f1=smoothstep(.35,.95,max(e.x,e.y));vec2 a=fract(p)-.5;float d1=abs(abs(a.x)+abs(a.y)-.5),d2=abs(length(a)-.30),d3=min(abs(a.x),abs(a.y));
  float k=min(min(d1,d2),d3+.02),m=1.-smoothstep(.05,.05+max(e.x,e.y),k);m=mix(m,.52,f1);vec3 g=vec3(.10,.13,.15)*lit+mirror(r,sky0)*(.2+.5*fz);g+=dark*vec3(1.,.66,.30)*.8;
  c=mix(g,C*lit*1.05+sunC*spec*.12,m);c*=1.-.25*band(fract(y/11.7),.0,.07,.02+fwidth(y/11.7));
 }else if(st==${DIAGRID}.){ // steel diagrid over curved glass
  float fl=mix(band(fract(y/3.9),-.1,.18,.05+min(fwidth(y/3.9),.3)),.2,smoothstep(.4,1.,fwidth(y/3.9)));vec3 g=C*vec3(.26,.31,.36)*lit+mirror(r,sky0)*(.32+.6*fz)+sunC*spec;g*=1.-.45*fl;
  float a=(F.x/14.+y/28.),b=(F.x/14.-y/28.),ea=fwidth(a);float k=max(bar(a,.055,min(ea,.25)),bar(b,.055,min(ea,.25)));k=mix(k,.2,smoothstep(.4,1.,ea));g+=dark*vec3(.55,.7,1.)*.25;
  c=mix(g,vec3(.86,.88,.9)*lit,k);c+=dark*k*vec3(1.,.55,.8)*.5;
 }else if(st==${GOLD}.){ // Lusail Stadium: folded golden triangles with openings
  vec2 g2=vec2(F.x/11.,y/9.5);float row=floor(g2.y);g2.x+=mod(row,2.)*.5;vec2 a=fract(g2);float t=abs(a.x-.5)*2.,up=step(t,a.y);float ed=abs(t-a.y),ew=fwidth(g2.x)*2.+.02;
  c=C*lit*(up>.5?1.08:.80)+sunC*spec*.35;float hole=(up>.5?1.-smoothstep(.0,.2,length(a-vec2(.5,.68))-.10):0.)*(1.-smoothstep(.3,.8,ew));c=mix(c,vec3(.16,.10,.05)*lit+dark*vec3(1.,.7,.3),hole*.85);c*=1.-.35*(1.-smoothstep(.04,.04+ew,ed));
 }else if(st==${ROOF}.){float x=F.x/12.,ex=fwidth(x);c*=1.-.16*bar(x,.05,min(ex,.2))*(1.-smoothstep(.4,1.,ex));c+=(mirror(r,sky0)*.12+sunC*spec*.4)*(.4+fz);
 }else c+=sunC*pow(max(dot(r,sun),0.),18.)*.05*step(.001,nl);
 c=air(tone(c),w,eye,sun,haze,sunC,near,far);gl_FragColor=vec4(c,1.);}`;
// flat black copy of the city, laid on the ground
const SVS=`uniform vec3 sun;varying vec3 w;void main(){vec3 p=position;p.xz-=sun.xz/max(sun.y,.2)*p.y;p.y=0.;w=p;gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}`;
const SFS=`precision highp float;varying vec3 w;uniform vec3 eye;uniform float near,far,dark;void main(){gl_FragColor=vec4(.03,.05,.09,.50*(1.-dark)*(1.-smoothstep(near,far,length(eye-w))));}`;
const DVS=`varying float z;void main(){gl_Position=projectionMatrix*viewMatrix*vec4(position,1.);z=gl_Position.z*.5+.5;}`;
const DFS=`precision highp float;varying float z;void main(){vec4 e=fract(vec4(1.,255.,65025.,16581375.)*min(z,.99999));e-=e.yzww*vec4(1./255.,1./255.,1./255.,0.);gl_FragColor=e;}`;

/* roads, taxiways and runways: k = 1 road, 2 taxiway, 3 apron, 4 runway; g = metres across and along, a.x = half width, a.y = lanes (minus: one way) */
const GVS=`attribute float k;attribute vec2 g,a;varying vec2 G,A;varying float K;varying vec3 w;void main(){w=position;G=g;A=a;K=k;gl_Position=projectionMatrix*viewMatrix*vec4(position,1.);}`;
const GFS=`precision highp float;varying vec2 G,A;varying float K;varying vec3 w;uniform vec3 sun,sunC,amb,haze,eye;uniform float dark,near,far;${TONE}
float h(vec2 p){return fract(sin(dot(p,vec2(41.3,289.1)))*43758.5);}
float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
float px;float ln(float x,float c,float wd){return clamp((wd*.5-abs(x-c))/max(px,.02)+.5,0.,1.)*min(1.,wd/max(px,.001)*.9);}
float box(vec2 p,vec2 c,vec2 s){vec2 d=s*.5-abs(p-c);vec2 f=max(fwidth(p),vec2(.02));return clamp(d.x/f.x+.5,0.,1.)*clamp(d.y/f.y+.5,0.,1.);}
float seg(vec2 p,vec2 a,vec2 b,float r){vec2 q=p-a,l=b-a;float d=length(q-l*clamp(dot(q,l)/dot(l,l),0.,1.));return clamp((r-d)/max(fwidth(d),.05)+.5,0.,1.);}
float digit(vec2 p,float d){ // simple 6 x 12 m figures
 if(d<1.5)return seg(p,vec2(0,-6),vec2(0,6),.9);
 if(d<6.5)return max(max(max(seg(p,vec2(2.6,5.4),vec2(-2.,2.),.9),seg(p,vec2(-2.4,2.),vec2(-2.4,-5.2),.9)),max(seg(p,vec2(-2.4,-5.2),vec2(2.4,-5.2),.9),seg(p,vec2(2.4,-5.2),vec2(2.4,.2),.9))),seg(p,vec2(-2.4,.2),vec2(2.4,.2),.9));
 return max(seg(p,vec2(-2.6,6),vec2(-2.6,-5.2),.9),seg(p,vec2(-2.6,-5.2),vec2(2.6,-5.2),.9));}
void main(){float dist=length(eye-w),al=1.;vec2 fw=fwidth(G);px=fw.x;vec3 c;vec3 white=vec3(.86,.86,.83),yel=vec3(.86,.62,.10);float gr=n(G*vec2(1.,.12))*.5+n(G*3.)*.3*(1.-smoothstep(.2,1.,px));
 if(K<1.5){float W=A.x,L=abs(A.y),lw=(W*2.-1.4)/L;c=vec3(.215,.215,.225)*(.85+.3*gr);al=1.-smoothstep(W-.6-px,W+px*.5,abs(G.x));float vis=1.-smoothstep(.5,2.6,px);
  float x=(G.x+W-.7)/lw,k=abs(fract(x+.5)-.5)*lw;float edge=step(.5,floor(x+.5))*step(floor(x+.5),L-.5);float dash=step(fract(G.y/12.),.36);dash=mix(dash,.36,smoothstep(3.,9.,fw.y));
  c=mix(c,white,clamp((.09-k)/max(px,.03)+.5,0.,1.)*edge*dash*vis);c=mix(c,A.y<0.?white:yel,max(ln(abs(G.x),W-.8,.18),A.y<0.?0.:ln(G.x,0.,.3))*vis);
  al*=1.-smoothstep(2.,W*1.3,px);al*=.92;
  c+=dark*vec3(1.,.62,.26)*.55*(.5+.5*cos(G.y/35.*6.283));
 }else if(K<2.5){c=vec3(.27,.27,.28)*(.85+.3*gr);al=1.-smoothstep(A.x-.5-px,A.x+px*.5,abs(G.x));float v2=1.-smoothstep(1.,5.,px);c=mix(c,yel,ln(G.x,0.,.4)*v2);c=mix(c,yel*.9,ln(abs(G.x),A.x-1.4,.35)*v2);al*=1.-smoothstep(4.,18.,px);
 }else if(K<3.5){vec2 q=w.xz/${M};vec2 s=abs(fract(q/15.)-.5)*15.,f=fwidth(q);float jn=max(clamp((.12-(7.5-s.x))/max(f.x,.05)+.5,0.,1.),clamp((.12-(7.5-s.y))/max(f.y,.05)+.5,0.,1.))*(1.-smoothstep(.3,2.,max(f.x,f.y)));
  c=vec3(.56,.54,.50)*(.90+.12*h(floor(q/15.))+.12*n(q*.04));c*=1.-.3*jn;c*=1.-.22*smoothstep(.55,.9,n(q*.09))*(1.-smoothstep(1.,6.,f.x));
 }else{ // runway: G.y runs from 0 at the threshold we land on to A.y at the far end
  float y=G.y,Y=min(y,A.y-y),x=G.x;vec2 p=vec2(y<A.y*.5?x:-x,Y);float half_=30.,ax=abs(x);
  c=vec3(.235,.235,.245)*(.86+.28*gr);c*=1.-.10*step(.5,fract(y/60.))*(1.-smoothstep(1.,6.,px)); al=1.-smoothstep(37.-px,37.+px,ax);if(ax>half_)c=vec3(.33,.32,.31)*(.85+.3*gr);
  float rub=exp(-pow((ax-5.5)/3.6,2.))*smoothstep(120.,330.,Y)*(1.-smoothstep(620.,1000.,Y))*(.65+.5*n(vec2(x*2.2,y*.03)));c*=1.-.72*min(rub,1.);
  float m=ln(ax,half_-.5,.9);m=max(m,ln(x,0.,.9)*step(75.,Y)*mix(step(fract(y/50.),.6),.6,smoothstep(12.,40.,fw.y)));
  float bx=(ax-3.6)/3.6;if(Y>6.&&Y<36.&&ax>1.8&&ax<27.){float b=abs(fract(bx+.5)-.5)*3.6;m=max(m,clamp((.9-b)/max(px,.03)+.5,0.,1.)*box(vec2(0.,Y),vec2(0.,21.),vec2(9.,30.)));}
  bool ld=y<A.y*.5;m=max(m,ld?max(digit(p-vec2(-4.4,62.),1.),digit(p-vec2(3.6,62.),6.)):max(digit(p-vec2(-4.4,62.),6.),digit(p-vec2(3.6,62.),4.)));
  m=max(m,box(vec2(ax,Y),vec2(12.,430.),vec2(8.,60.)));                                                 // aiming point
  for(int i=0;i<5;i++){float f=float(i);if(i==1)continue;float cnt=i==0?3.:i<3?2.:1.;float z=150.+f*150.;if(Y>z-2.&&Y<z+25.){float b=abs(fract((ax-9.)/3.+.5)-.5)*3.;m=max(m,clamp((.9-b)/max(px,.03)+.5,0.,1.)*step(7.6,ax)*step(ax,7.6+cnt*3.)*box(vec2(0.,Y),vec2(0.,z+11.),vec2(9.,22.5)));}}
  c=mix(c,white,min(m,1.)*(.95-.35*rub));}
 c*=amb*1.05+sunC*max(sun.y,.12)*1.05+dark*.06;c=air(tone(c),w,eye,sun,haze,sunC,near,far);gl_FragColor=vec4(c,al);}`;

/* ---------- geometry ---------- */
function build(U,X,Z,R){
 const P=[],N=[],C=[],F=[],I=[],a=new T.Vector3(),b=new T.Vector3(),c=new T.Vector3(),white=new T.Color('#fff');
 const hex=h=>h.isColor?h:new T.Color(h),frac=x=>((x%1)+1)%1;
 const vert=(x,y,z,nx,ny,nz,k,u,s)=>{P.push(x,y,z);N.push(nx,ny,nz);C.push(k.r,k.g,k.b);F.push(u,s);return P.length/3-1};
 const area=r=>{let s=0;for(let i=0;i<r.length;i++){const p=r[i],q=r[(i+1)%r.length];s+=p[0]*q[1]-q[0]*p[1]}return s};
 const cap=(ring,y,k,s,up=1)=>{const o=P.length/3;ring.forEach(q=>vert(q[0],y,q[1],0,up,0,k,0,s));T.ShapeUtils.triangulateShape(ring.map(q=>new T.Vector2(q[0],-q[1])),[]).forEach(t=>I.push(o+t[0],o+t[1],o+t[2]))};
 // walls between two rings of the same length. smooth: blend normals round the ring (for curved buildings)
 const band=(r0,y0,r1,y1,k,s,smooth)=>{const n=r0.length,big=Math.abs(area(r0))>Math.abs(area(r1))?r0:r1,flip=area(big)>0?-1:1,nn=[],us=[0];
  for(let i=0;i<n;i++){const j=(i+1)%n,p=r0[i],q=r0[j],p1=r1[i],q1=r1[j];a.set(q[0]-p[0]+q1[0]-p1[0],0,q[1]-p[1]+q1[1]-p1[1]);b.set((p1[0]-p[0]+q1[0]-q[0])/2,y1-y0,(p1[1]-p[1]+q1[1]-q[1])/2);c.crossVectors(a,b).normalize().multiplyScalar(flip);nn.push([c.x,c.y,c.z]);us.push(us[i]+Math.max(Math.hypot(q[0]-p[0],q[1]-p[1]),Math.hypot(q1[0]-p1[0],q1[1]-p1[1]))/M)}
  for(let i=0;i<n;i++){const j=(i+1)%n;let A=nn[i],B=nn[i];if(smooth){const mix=(u,v)=>{const x=u[0]+v[0],y=u[1]+v[1],z=u[2]+v[2],l=Math.hypot(x,y,z)||1;return [x/l,y/l,z/l]};A=mix(nn[(i+n-1)%n],nn[i]);B=mix(nn[i],nn[j])}
   const o=vert(r0[i][0],y0,r0[i][1],...A,k,us[i],s);vert(r0[j][0],y0,r0[j][1],...B,k,us[i+1],s);vert(r1[j][0],y1,r1[j][1],...B,k,us[i+1],s);vert(r1[i][0],y1,r1[i][1],...A,k,us[i],s);I.push(o,o+1,o+2,o,o+2,o+3)}};
 const mid=r=>{let x=0,z=0;r.forEach(q=>{x+=q[0]/r.length;z+=q[1]/r.length});return [x,z]};
 const scale=(r,k,t=0)=>{const [x,z]=mid(r),cs=Math.cos(t),sn=Math.sin(t);return r.map(q=>{const dx=(q[0]-x)*k,dz=(q[1]-z)*k;return [x+dx*cs-dz*sn,z+dx*sn+dz*cs]})};
 const quad=(p,k,s,uv)=>{a.subVectors(p[1],p[0]);b.subVectors(p[3],p[0]);c.crossVectors(a,b).normalize();const nx=c.x,ny=c.y,nz=c.z,o=vert(p[0].x,p[0].y,p[0].z,nx,ny,nz,k,uv?uv[0]:0,s);for(let i=1;i<4;i++)vert(p[i].x,p[i].y,p[i].z,nx,ny,nz,k,uv?uv[i]:0,s);I.push(o,o+1,o+2,o,o+2,o+3)};
 // helpers that work in metres (x east, y up, z south) around a point
 const place=(lo,la,rot=0)=>{const ox=X(lo),oz=Z(la),cs=Math.cos(rot),sn=Math.sin(rot),at=(x,z)=>[ox+(x*cs-z*sn)*M,oz+(x*sn+z*cs)*M],v=(x,y,z)=>{const p=at(x,z);return new T.Vector3(p[0],y*M,p[1])};
  const o={at,v,ring:r=>r.map(q=>at(q[0],q[1])),
   // rings: [height, ring] from the ground up
   stack(rings,k,s,opt={}){const R=rings.map(([y,r])=>[y*M,o.ring(r)]),pk=(x,i)=>Array.isArray(x)?x[Math.min(i,x.length-1)]:x;for(let i=1;i<R.length;i++)band(R[i-1][1],R[i-1][0],R[i][1],R[i][0],hex(pk(k,i-1)),pk(s,i-1),opt.smooth);if(opt.close!==false)cap(R[R.length-1][1],R[R.length-1][0],hex(opt.top||pk(k,99)),SOLID+.1);return o},
   box(x,z,w,d,y0,y1,k,s=SOLID+.1,t=0){const cs2=Math.cos(t),sn2=Math.sin(t),r=[[-w/2,-d/2],[w/2,-d/2],[w/2,d/2],[-w/2,d/2]].map(q=>[x+q[0]*cs2-q[1]*sn2,z+q[0]*sn2+q[1]*cs2]);return o.stack([[y0,r],[y1,r]],k,s)},
   dome(x,z,r,y0,h,k,s=SOLID+.1,n=20){const m=6,g=[];for(let i=0;i<=m;i++){const q=i/m*Math.PI/2*.985;g.push([y0+Math.sin(q)*h,ell(n,r*Math.cos(q),r*Math.cos(q)).map(p=>[p[0]+x,p[1]+z])])}return o.stack(g,k,s,{smooth:true})},
   pole(p,q,r0,r1,k,n=8){const A=v(...p),B=v(...q),d=B.clone().sub(A).normalize(),e=new T.Vector3(0,1,0);if(Math.abs(d.y)>.9)e.set(1,0,0);const u=new T.Vector3().crossVectors(d,e).normalize(),w=new T.Vector3().crossVectors(d,u),g=(S,r,i)=>{const t=i/n*TAU;return S.clone().addScaledVector(u,Math.cos(t)*r*M).addScaledVector(w,Math.sin(t)*r*M)};for(let i=0;i<n;i++)quad([g(A,r0,i),g(A,r0,i+1),g(B,r1,i+1),g(B,r1,i)],hex(k),SOLID+.1);return o}};return o};
 const ell=(n,rx,rz,t=0,sq=0)=>Array.from({length:n},(_,i)=>{const q=i/n*TAU+t,cs=Math.cos(q),sn=Math.sin(q),e=sq?Math.pow(Math.pow(Math.abs(cs),sq)+Math.pow(Math.abs(sn),sq),-1/sq):1;return [cs*rx*e,sn*rz*e]});
 const turn=(r,t)=>r.map(([x,z])=>[x*Math.cos(t)-z*Math.sin(t),x*Math.sin(t)+z*Math.cos(t)]);
 const lerp=(q,t)=>{let i=1;while(i<q.length-1&&q[i][0]<t)i++;const A=q[i-1],B=q[i],k=Math.min(1,Math.max(0,(t-A[0])/(B[0]-A[0])));return A[1]+(B[1]-A[1])*k*k*(3-2*k)};
 const gap=[]; // where a landmark takes the place of a plain outline: lon, lat, radius
 const clear=(lo,la,r)=>gap.push([X(lo),Z(la),r*M]);

 landmarks();airport();

 /* the other eleven thousand buildings */
 const SAND=['#dcc19a','#d2ab80','#e4d0ae','#cfa07a','#dfc8a6'],LOWC=['#ddd0ba','#d2c2a8','#e8e0d2','#c6b59d','#d8ccba','#efe9dd'],GLS=['#9cc0d2','#b4c8cb','#7ea6ba','#c9cfc6','#8fb4c6','#c2b08c','#7b97a2','#d8d6cd','#a9b7bd'],LUS=['#e6e0d5','#d4d8d8','#dcd3c2','#c9d2d6'],MET=['#cdd3d8','#bfc7cd'],TILE=['#a85f43','#b56c4b','#9c5a42'];
 const tone=(l,r)=>new T.Color(l[r*l.length|0]);
 const raw=atob(window.CITY),B=new Uint8Array(raw.length);for(let i=0;i<raw.length;i++)B[i]=raw.charCodeAt(i);const D=new DataView(B.buffer);
 for(let i=0,id=1;i<B.length;id++){const base=D.getUint16(i,true)/10*M,hm=D.getUint16(i+2,true)/10,st=B[i+4],n=B[i+5];i+=6;const r=[];for(let k=0;k<n;k++,i+=4)r.push([X(51.39+D.getUint16(i,true)/65535*.25),Z(25.23+D.getUint16(i+2,true)/65535*.225)]);
  const [mx,mz]=mid(r);if(gap.some(g=>Math.hypot(g[0]-mx,g[1]-mz)<g[2]))continue;
  const rn=frac(Math.sin(id*127.1)*43758.5),h=hm*M,fr=Math.min(.98,Math.max(.02,rn)),span=Math.sqrt(Math.abs(area(r))/2)/M;
  const k=tone(st===1?GLS:st===2?SAND:st===3?MET:st===4?LUS:LOWC,rn),q2=frac(rn*37.7);
  const kind=st===1?(hm<40?RIBBON:q2<.45?GLASS:q2<.68?FINS:q2<.88?RIBBON:GLASS):st===4&&hm>45?(q2<.5?RIBBON:LUSAIL):st,s=kind+fr;
  if(st===2&&hm>=60){ // The Pearl: sand towers with corner bays, a stepped crown and a tiled hip roof
   const r1=scale(r,.86),r2=scale(r,.72),r3=scale(r,.14),t=tone(TILE,rn),cr=k.clone().lerp(white,.25),p0=scale(r,1.05);band(p0,base,p0,12*M,cr,PUNCHED+fr);cap(p0,12*M,cr,SOLID+.1);band(r,12*M,r,h*.86,k,s);for(const q of [.3,.58]){const e=scale(r,1.025);band(e,h*q,e,h*q+1.3*M,cr,SOLID+.1);cap(e,h*q+1.3*M,cr,SOLID+.1)}
   const e=scale(r,1.05);band(e,h*.86,e,h*.86+1.8*M,cr,SOLID+.1);cap(e,h*.86+1.8*M,cr,SOLID+.1);band(r1,h*.86,r1,h*.95,k,s);cap(r1,h*.95,cr,SOLID+.1);band(r2,h*.95,r3,h*.95+11*M,t,SOLID+.1);cap(r3,h*.95+11*M,t,SOLID+.1);continue}
  if(hm>70){ // towers: podium, shaft, a crown with some character, plant on the roof
   const pod=scale(r,1.16),roof=k.clone().lerp(white,.2),v=frac(rn*91.3);if(hm>100){band(pod,base,pod,11*M,roof,TERMINAL+fr);cap(pod,11*M,roof,SOLID+.1)}
   if(v<.22&&n<=12){band(r,base,r,h*.8,k,s);const t=scale(r,.8);band(r,h*.8,t,h*.97,k,s);cap(t,h*.97,roof,SOLID+.1)} // tapering top
   else if(v<.42){const t=scale(r,.86),u=scale(r,.6);band(r,base,r,h*.82,k,s);cap(r,h*.82,roof,SOLID+.1);band(t,h*.82,t,h*.93,k,s);cap(t,h*.93,roof,SOLID+.1);band(u,h*.93,u,h,k,s);cap(u,h,roof,SOLID+.1)}
   else if(v<.6&&n<=8){const o=o2(r,mx,mz,rn);band(r,base,r,h*.88,k,s);slant(r,h*.88,o,h*.12,k,s,roof)} // cut at an angle
   else{const t=scale(r,.965),u=scale(r,.62);band(r,base,r,h*.95,k,s);cap(r,h*.95,roof,SOLID+.1);band(t,h*.95,t,h*.975,k,SOLID+.1);cap(t,h*.95+.1*M,roof,SOLID+.1);band(u,h*.95,u,h,roof,METAL+fr);cap(u,h,roof,SOLID+.1)}
   if(v>.8){const t=scale(r,.03);band(t,h*.95,scale(r,.008),h+30*M,roof,SOLID+.1)}continue}
  const roof=st===2&&hm<16?tone(TILE,rn).lerp(k,rn>.45?.75:.1):k.clone().lerp(white,.2);band(r,base,r,h,k,s);
  if(span>14&&hm>5&&base<M){const t=scale(r,1-1.2/span*2);band(t,h,t,h-.9*M,k,SOLID+.1);cap(t,h-.9*M,roof,SOLID+.1);if(span<70||n<=6){const u=scale(r,.16+.12*q2,q2);band(u,h-.9*M,u,h+(2+2*q2)*M,roof,METAL+fr);cap(u,h+(2+2*q2)*M,roof,SOLID+.1)}}else cap(r,h,roof,s)}
 function o2(r,mx,mz,rn){const t=rn*TAU;return r.map(q=>((q[0]-mx)*Math.cos(t)+(q[1]-mz)*Math.sin(t))/(Math.sqrt(Math.abs(area(r)))*.9))}
 function slant(r,y,o,h,k,s,roof){const top=r.map((q,i)=>y+h*Math.min(1,Math.max(.02,.5+o[i]))),n=r.length,f=area(r)>0?-1:1;for(let i=0,u=0;i<n;i++){const j=(i+1)%n,p=r[i],q=r[j],l=Math.hypot(q[0]-p[0],q[1]-p[1]),nx=-(q[1]-p[1])/l*f,nz=(q[0]-p[0])/l*f,e=vert(p[0],y,p[1],nx,0,nz,k,u,s);u+=l/M;vert(q[0],y,q[1],nx,0,nz,k,u,s);vert(q[0],top[j],q[1],nx,0,nz,k,u,s);vert(p[0],top[i],p[1],nx,0,nz,k,u-l/M,s);I.push(e,e+1,e+2,e,e+2,e+3)}
  const e=P.length/3;r.forEach((q,i)=>vert(q[0],top[i],q[1],0,.98,0,roof,0,SOLID+.1));T.ShapeUtils.triangulateShape(r.map(q=>new T.Vector2(q[0],-q[1])),[]).forEach(t=>I.push(e+t[0],e+t[1],e+t[2]))}

 /* ---------- landmarks ---------- */
 function landmarks(){
  let p,k;
  // Doha Tower (238 m): a round shaft in a mashrabiya skin, a dome and a needle
  clear(51.52835,25.31744,20);p=place(51.52835,25.31744);p.stack([[0,ell(40,30,30)],[6,ell(40,29,29)]],'#d8d6cf',SOLID+.1);
  {const r=[[6,22.5],[60,22.5],[120,22.5],[178,22.4],[188,21.6],[196,19.8],[203,16.8],[209,12.6],[213,7.5],[215,2]];p.stack(r.map(([y,q])=>[y,ell(40,q,q)]),'#c3c6c4',LATTICE+.5,{smooth:true});p.pole([0,214,0],[0,238,0],1.1,.2,'#dfe2e2')}
  // Tornado Tower (195 m): a hyperboloid held by a steel diagrid
  clear(51.52798,25.31929,25);p=place(51.52798,25.31929);{const g=[];for(let i=0;i<=16;i++){const u=i/16;g.push([195*u,ell(40,19.5+9*Math.pow((u-.62)/.62,2),19.5+9*Math.pow((u-.62)/.62,2))])}p.stack(g,'#8fb0c4',DIAGRID+.4,{smooth:true,top:'#a8adb0'});p.stack([[195,ell(24,12,12)],[200,ell(24,12,12)]],'#b7bdc0',SOLID+.1)}
  // Palm Towers (245 m): twins with bowed faces that draw in to a point
  for(const lo of [51.52614,51.52739]){clear(lo,25.3183,18);p=place(lo,25.3183);p.stack([[0,ell(32,30,28,.39,6)],[14,ell(32,29,27,.39,6)]],'#d9d5cb',TERMINAL+.3);const g=[];for(let i=0;i<=14;i++){const u=i/14,q=lerp([[0,18],[.5,20],[.8,18.5],[1,11]],u);g.push([14+206*u,ell(32,q,q*1.08,.39,5)])}p.stack(g,'#7ea6b8',GLASS+.35);p.stack([[220,ell(4,11,11,.785)],[238,ell(4,4,4,.785)]],'#a9c0ca',FINS+.3);p.pole([0,236,0],[0,258,0],.9,.2,'#dde2e4')}
  // Al Bidda Tower (215 m): a rounded triangle that twists 60 degrees as it climbs
  clear(51.52622,25.31639,20);p=place(51.52622,25.31639);{const g=[],tri=(r,t)=>Array.from({length:36},(_,i)=>{const q=i/36*TAU,e=r*(1+.17*Math.cos(3*q));return [Math.cos(q+t)*e,Math.sin(q+t)*e]});for(let i=0;i<=28;i++){const u=i/28;g.push([197*u,tri(20.5-2.5*Math.sin(u*Math.PI)+u*1.5,u*1.047)])}p.stack(g,'#86a9bb',GLASS+.62,{smooth:true});p.stack([[197,tri(22,1.047)],[206,tri(21.6,1.1)],[215,tri(20.6,1.15)]],'#a8c2cf',DIAGRID+.6,{smooth:true})}
  // World Trade Center Doha (241 m): a round shaft in a bowed sleeve, with a halo at the top
  clear(51.52718,25.3169,25);p=place(51.52718,25.3169,.25);p.stack([[0,ell(36,17,17)],[232,ell(36,17,17)]],'#7f9fb2',GLASS+.2,{smooth:true});{const g=[];for(let i=0;i<=10;i++){const u=i/10;g.push([205*u,ell(36,15+3*Math.sin(u*3.14),33-10*u).map(q=>[q[0],q[1]+6])])}p.stack(g,'#9db7c2',RIBBON+.4,{smooth:true})}p.stack([[228,ell(36,18,18)],[230,ell(36,25,25)],[233,ell(36,25,25)],[234,ell(36,18,18)]],'#d5dbdd',SOLID+.1,{smooth:true}).pole([0,232,0],[0,250,0],1,.3,'#dde2e4');
  // The Kempinski residences (253 m): a stepped sandstone tower with a pointed crown
  clear(51.53099,25.3286,18);p=place(51.53099,25.3286);[[24,0,60],[21,60,165],[17.5,165,212],[13,212,230]].forEach(([r,y0,y1],i)=>{p.stack([[y0,ell(8,r*1.05,r*1.05,.39)],[y1,ell(8,r*1.05,r*1.05,.39)]],'#d9bf98',PUNCHED+.3);p.stack([[y1-2,ell(8,r*1.1,r*1.1,.39)],[y1+1.5,ell(8,r*1.1,r*1.1,.39)]],'#ead9bb',SOLID+.1)});p.stack([[231,ell(8,11,11,.39)],[246,ell(8,2,2,.39)]],'#8a9aa0',SOLID+.1).pole([0,244,0],[0,258,0],.8,.2,'#ddd');
  // Sheraton Grand (1979): a stepped pyramid on the point of the Corniche
  clear(51.53688,25.3192,60);p=place(51.53688,25.3192,.5);{const tri=r=>[-1,1,3].flatMap(i=>[-.2,.2].map(d=>[Math.cos(i*1.0472+d)*r,Math.sin(i*1.0472+d)*r]));p.stack([[0,tri(118)],[7,tri(118)]],'#e2d9c7',RIBBON+.3);for(let i=0;i<13;i++){const r=94-i*5.7,y=7+i*3.7;p.stack([[y,tri(r)],[y+2.7,tri(r)]],'#a79a84',RIBBON+.3);p.stack([[y+2.6,tri(r+1.5)],[y+3.7,tri(r+1.2)]],'#e2d8c6',SOLID+.1)}p.stack([[55,tri(18)],[62,tri(16)]],'#d9cdb8',PUNCHED+.4)}
  // Lusail Plaza towers (301 m and 215 m): four leaning, fluted leaves around the plaza
  [[51.50672,25.41832,301,.7],[51.507,25.41707,301,2.4],[51.50552,25.41671,215,3.8],[51.50524,25.41802,215,5.5]].forEach(([lo,la,H,t],j)=>{clear(lo,la,25);p=place(lo,la,Math.atan2(25.4175-la,(lo-51.50612)*-1)*-1);const g=[],n=40;for(let i=0;i<=24;i++){const u=i/24,rx=lerp([[0,22],[.25,29],[.6,26],[.88,17],[1,8]],u),rz=lerp([[0,21],[.25,27],[.6,24],[.88,15],[1,5]],u);g.push([H*u,ell(n,rx,rz,0,2.6).map(([x,z])=>[x+Math.sin(u*2.6)*5,z])])}p.stack(g,'#8fa9b4',FINS+.2+j*.1,{smooth:true});p.stack([[0,ell(n,36,34)],[9,ell(n,34,32)]],'#d9d6ce',TERMINAL+.2)});
  // Katara Towers (211 m): two crossed scimitars, seen from the sea
  clear(51.53125,25.38942,110);for(const sd of [-1,1]){p=place(51.5310,25.3890);const g=[],m=44;for(let i=0;i<=m;i++){const u=i/m,t=.13+u*2.60,wd=(44*Math.pow(1-u,.85)+5)*.5,dp=(46*(1-u*.78))*.5,ox=Math.sin(t),oy=-Math.cos(t),mk=(o,z)=>{const r=104+o;return p.v(z,Math.max(0,106+r*oy),sd*(r*ox+5))};g.push([mk(wd,-dp*.55),mk(wd,dp*.55),mk(wd*.3,dp),mk(-wd*.8,dp*.62),mk(-wd,0),mk(-wd*.8,-dp*.62),mk(wd*.3,-dp)])}
   const K=[new T.Color('#c9b890'),new T.Color('#9fb0b4'),new T.Color('#9fb0b4'),new T.Color('#b7c0c0'),new T.Color('#b7c0c0'),new T.Color('#9fb0b4'),new T.Color('#9fb0b4')];for(let i=1;i<g.length;i++)for(let j=0;j<7;j++){const L=g[i][j].distanceTo(g[i-1][j])/M,w0=j*9;quad([g[i-1][j],g[i-1][(j+1)%7],g[i][(j+1)%7],g[i][j]],K[j],j?RIBBON+.3:SOLID+.1,[w0,w0+9,w0+9,w0])}}
  p=place(51.5310,25.3890);p.stack([[0,ell(48,46,150,0,3)],[14,ell(48,42,144,0,3)],[19,ell(48,34,120,0,3)]],['#d9cfb8','#cbbd9f'],[TERMINAL+.3,SOLID+.1],{top:'#e2dac8'});
  // Lusail Stadium: a golden bowl with a dipping rim
  clear(51.4904,25.4209,170);p=place(51.4904,25.4209);{const n=72,q=(r,y,d)=>[y,ell(n,r,r),d],bowl=(o,k,s)=>{for(let i=1;i<o.length;i++){for(let j=0;j<n;j++){const h=(e,j)=>e[0]+(e[2]||0)*Math.cos(j/n*TAU*2),A=o[i-1],B2=o[i],V=(e,j)=>p.v(e[1][j%n][0],h(e,j),e[1][j%n][1]),r=A[1][0][0]>B2[1][0][0]?A[1][0][0]:B2[1][0][0];quad([V(A,j+1),V(A,j),V(B2,j),V(B2,j+1)],hex(k[i-1]),s[i-1],[(j+1)/n*TAU*r,j/n*TAU*r,j/n*TAU*r,(j+1)/n*TAU*r])}}};
   bowl([q(122,0),q(140,20),q(152,42,1),q(156,58,3),q(153,74,6),q(112,69,3),q(104,66,2),q(98,58,2),q(66,3)],['#c99a4a','#d0a454','#d8ae60','#dcb56a','#efeade','#d8d2c6','#6d3a3f','#6d3a3f'],[GOLD+.3,GOLD+.3,GOLD+.3,GOLD+.3,ROOF+.2,SOLID+.1,SOLID+.1,SOLID+.1]);p.stack([[1,ell(40,68,54)],[1.6,ell(40,67,53)]],'#4f8f3f',SOLID+.1)}
  // Al Thumama Stadium: the white gahfiya cap
  clear(51.5321,25.2353,150);p=place(51.5321,25.2353);p.stack([[0,ell(56,104,104)],[16,ell(56,117,117)],[34,ell(56,121,121)],[48,ell(56,115,115)],[55,ell(56,98,98)],[56,ell(56,72,72)],[40,ell(56,70,70)],[2,ell(56,48,42)]],['#ece7dd','#efeae0','#f2eee5','#f4f1ea','#f6f4ee','#cfc8bb','#7b2a3e','#4f8f3f'],[LATTICE+.3,LATTICE+.3,LATTICE+.3,LATTICE+.3,ROOF+.2,SOLID+.1,SOLID+.1,SOLID+.1],{smooth:true});
  // Al Bayt Stadium: a black-striped bayt al sha'ar tent
  p=place(51.4881,25.6522);{const q=(y,x,z)=>[y,ell(48,x,z,0,4.5)];p.stack([q(0,192,152),q(12,184,144),q(17,181,141),q(24,170,131),q(28,162,124),q(35,138,103),q(39,122,90),q(44,78,56),q(38,76,54),q(3,58,38)],['#efe7d6','#3b2c27','#efe7d6','#3b2c27','#efe7d6','#3b2c27','#f4eee2','#b9a88f','#6b2436','#4f8f3f'],SOLID+.1);for(let i=0;i<14;i++){const t=(i+.5)/14*TAU,x=Math.cos(t),z=Math.sin(t);p.pole([x*196,0,z*156],[x*132,50,z*98],1.4,.8,'#d9cdb6')}}
  // Khalifa International Stadium: two great arches and a white membrane roof
  p=place(51.44829,25.26365);p.stack([[0,ell(56,128,128)],[14,ell(56,136,136)],[34,ell(56,134,134)],[36,ell(56,92,96)],[28,ell(56,90,94)],[2,ell(56,58,72)]],['#d8d2c6','#e4dfd4','#f3f1ec','#cfc9bf','#7b2a3e','#4f8f3f'],[TERMINAL+.4,LUSAIL+.4,ROOF+.2,SOLID+.1,SOLID+.1,SOLID+.1],{smooth:true});
  for(const sd of [-1,1]){let q=null;for(let i=0;i<=28;i++){const u=i/28*2-1,y=100*(1-u*u),w=[sd*(118+y*.34),y,u*138];if(q)p.pole(q,w,2.4,2.4,'#eef0f1',6);if(i>4&&i<24&&i%2)p.pole(w,[sd*126,35,u*96],.35,.35,'#e6e8ea',4);q=w}}
  // Aspire Tower, The Torch (300 m)
  p=place(51.44475,25.26252);{const r=[[0,21],[16,17],[60,12.5],[96,12.5],[112,17],[146,17.5],[160,13],[196,12.5],[210,18],[238,22],[252,21],[268,14],[292,9.5],[300,7]],g=[];for(let i=0;i<=40;i++){const y=i*7.5;g.push([y,ell(28,lerp(r,y),lerp(r,y))])}p.stack(g,'#a9bcc6',DIAGRID+.5,{smooth:true})}
  // Museum of Islamic Art: turned limestone blocks climbing to an octagonal tower on its own island
  clear(51.5394,25.29554,75);p=place(51.5394,25.29554,.42);{const L='#e9dfca',D2='#f0e8d6',sq=(r,t=.785)=>ell(4,r*1.414,r*1.414,t);p.stack([[-1,ell(4,104,92,.785)],[3,ell(4,102,90,.785)]],'#d9cdb4',SOLID+.1);p.stack([[3,sq(33)],[17,sq(33)]],L,SOLID+.1);p.stack([[17,sq(26,0)],[28,sq(26,0)]],D2,SOLID+.1);p.stack([[28,sq(19)],[37,sq(19)]],L,SOLID+.1);p.stack([[37,ell(8,20,20,.39)],[44,ell(8,17,17,.39)],[50,ell(8,12,12,.39)]],D2,SOLID+.1);
   for(const [x,z] of [[-29,-29],[29,-29],[29,29],[-29,29]])p.box(x,z,22,22,3,12,D2);p.box(-7.5,-33.4,6,1,18,24,'#2b2f31').box(7.5,-33.4,6,1,18,24,'#2b2f31').box(0,-33.2,16,1.2,3,14,'#33393c');p.box(72,6,46,30,3,13,L).box(58,-14,40,3,3,7,D2);for(let i=0;i<7;i++)p.box(44,-24+i*8,4,2,3,11,D2)}
  // National Museum of Qatar: a desert rose of interlocking discs
  clear(51.5492,25.2879,45);p=place(51.5492,25.2879);{const g=rng(2019),disc=(x,y,z,r,az,tl,k)=>{const nn=new T.Vector3(Math.sin(tl)*Math.cos(az),Math.cos(tl),Math.sin(tl)*Math.sin(az)),u=new T.Vector3(-Math.sin(az),0,Math.cos(az)),v=new T.Vector3().crossVectors(nn,u),n=30,th=1.5+r*.035,pt=(q,rr,o)=>{const Q=u.clone().multiplyScalar(Math.cos(q)*rr).addScaledVector(v,Math.sin(q)*rr).addScaledVector(nn,o);return p.v(x+Q.x,Math.max(-.5,y+Q.y),z+Q.z)},K=hex(k);
    for(const sd of [-1,1])for(let i=0;i<n;i++){const A=i/n*TAU,B2=(i+1)/n*TAU,e=[pt(A,r,sd*.25),pt(B2,r,sd*.25),pt(B2,r*.55,sd*th),pt(A,r*.55,sd*th)],f=[pt(A,r*.55,sd*th),pt(B2,r*.55,sd*th),pt(B2,.01,sd*th*1.25),pt(A,.01,sd*th*1.25)];quad(sd>0?e:e.reverse(),K,SOLID+.1);quad(sd>0?f:f.reverse(),K,SOLID+.1)}};
   const arc=[[-70,108],[-86,72],[-88,34],[-78,-6],[-58,-40],[-28,-66],[8,-84],[44,-92],[74,-78],[90,-48],[88,-12]];arc.forEach(([x,z],i)=>{for(let j=0;j<6;j++){const r=13+g()*g()*28,tl=j%3?1.15+g()*.4:.12+g()*.38;disc(x+(g()-.5)*34,j%3?r*.35+g()*4:12+g()*16,z+(g()-.5)*34,r,g()*TAU,tl,['#dcc7a4','#e4d2b3','#d3bc97'][j%3])}});arc.forEach(([x,z],i)=>p.box(x,z,26,26,0,11,'#cdb690',PUNCHED+.2,i*.5));p.box(38,6,44,30,0,9,'#d9c6a4',LOW+.3,.4)}
  // Fanar: the spiral minaret of the Islamic Cultural Center
  clear(51.53566,25.28898,50);p=place(51.53566,25.28898,.2);p.stack([[0,ell(8,38,38,.39)],[12,ell(8,38,38,.39)]],'#d8c3a0',PUNCHED+.3);p.box(0,0,34,34,12,20,'#dcc8a6',PUNCHED+.3);{let y=20,r=15;const n=20;for(let i=0;i<96;i++){const t=i/n*TAU,t2=(i+1)/n*TAU,y1=y+.42,r1=r-.105,A=[Math.cos(t)*r,y,Math.sin(t)*r],B2=[Math.cos(t2)*r1,y1,Math.sin(t2)*r1],K=hex('#e2cfae');quad([p.v(B2[0],y1,B2[2]),p.v(A[0],y,A[2]),p.v(A[0],y+7,A[2]),p.v(B2[0],y1+7,B2[2])],K,SOLID+.1);quad([p.v(B2[0],y1+7,B2[2]),p.v(A[0],y+7,A[2]),p.v(A[0]*.7,y+7,A[2]*.7),p.v(B2[0]*.7,y1+7,B2[2]*.7)],K,SOLID+.1);y=y1;r=r1}p.dome(0,0,3.6,y+4,5,'#eadcc2')}
  // Imam Muhammad ibn Abd al-Wahhab Mosque: a field of domes and one tall minaret
  clear(51.50512,25.31708,95);p=place(51.50512,25.31708,-.62);p.box(0,0,150,96,0,15,'#d9c19a',PUNCHED+.4).box(0,0,156,102,0,3,'#e6d3b1').box(0,0,152,98,15,17,'#e6d3b1');for(let i=0;i<9;i++)for(let j=0;j<5;j++){if(Math.abs(i-4)<2&&Math.abs(j-2)<2)continue;p.dome(-64+i*16,-36+j*18,5.6,17,6.5,'#e3cfab',SOLID+.1,14)}p.box(0,0,40,40,17,23,'#dec8a2',PUNCHED+.4).dome(0,0,17,23,18,'#e8d6b4',SOLID+.1,28).pole([0,40,0],[0,48,0],.4,.1,'#c9a24a');p.box(-66,62,9,9,0,44,'#dcc6a0').box(-66,62,11,11,44,46.5,'#e8d6b4').box(-66,62,6.5,6.5,46.5,58,'#dcc6a0').dome(-66,62,3.4,58,5,'#e8d6b4');
  // Education City: the mosque with two leaning minarets, the folded National Library and the diamond stadium
  p=place(51.44683,25.3174);p.stack([[0,ell(36,58,40,.3)],[12,ell(36,66,46,.3)],[24,ell(36,48,30,.3)],[30,ell(36,20,12,.3)]],'#f3f1ec',SOLID+.1,{smooth:true}).pole([30,20,-20],[92,90,-58],5,1,'#f4f2ee').pole([24,20,-30],[70,90,-86],5,1,'#f4f2ee');
  p=place(51.44162,25.31807);{const c0=[[-70,-70],[0,-58],[70,-70],[58,0],[70,70],[0,58],[-70,70],[-58,0]],ht=[24,5,24,5,24,5,24,5],K=hex('#eceeed');for(let i=0;i<8;i++){const j=(i+1)%8,A=c0[i],B2=c0[j];quad([p.v(B2[0],ht[j],B2[1]),p.v(A[0],ht[i],A[1]),p.v(0,20,0),p.v(0,20,0.5)],K,ROOF+.3);quad([p.v(A[0]*.7,0,A[1]*.7),p.v(B2[0]*.7,0,B2[1]*.7),p.v(B2[0],ht[j],B2[1]),p.v(A[0],ht[i],A[1])],hex('#9fb4bd'),TERMINAL+.3,[0,60,60,0])}}
  p=place(51.4245,25.3108);p.stack([[0,ell(24,96,108)],[18,ell(24,116,128,.13)],[40,ell(24,118,130)],[46,ell(24,104,116,.13)],[42,ell(24,72,82)],[2,ell(24,44,58)]],['#c9d0d3','#dfe4e6','#eef1f1','#f3f4f2','#8f9a9e','#4f8f3f'],[GOLD+.2,GOLD+.2,GOLD+.2,ROOF+.2,SOLID+.1,SOLID+.1]);
  // yachts in the Porto Arabia marina
  {const g=rng(41),W='#f7f7f4',D2='#3c4852';p=place(51.5440,25.3695);const hull=(x,z,t,L)=>{const w=L*.27,cs=Math.cos(t),sn=Math.sin(t),mk=(l,w0,w1)=>[[-l,-w0],[l*.45,-w1],[l,0],[l*.45,w1],[-l,w0]].map(([a,b])=>[x+a*cs-b*sn,z+a*sn+b*cs]);p.stack([[0,mk(L/2,w*.4,w*.42)],[L*.1,mk(L/2*1.04,w*.42,w*.5)]],W,SOLID+.1);p.stack([[L*.1,mk(L*.26,w*.34,w*.36)],[L*.16,mk(L*.24,w*.32,w*.34)]],D2,SOLID+.1,{top:W});if(L>16)p.stack([[L*.16,mk(L*.16,w*.28,w*.28)],[L*.21,mk(L*.14,w*.26,w*.26)]],D2,SOLID+.1,{top:W})};
   for(let i=0;i<300;i++){const t=g()*TAU,rr=205+Math.floor(g()*7)*31;if(t>.95&&t<1.75)continue;hull(Math.cos(t)*rr,Math.sin(t)*rr,t+(i%2?0:Math.PI)+1.571,9+g()*g()*24)}}
  // dhows in Doha Bay, with their high sterns and lanterns
  {const g=rng(73);for(let i=0;i<46;i++){const moored=i<30,lo=moored?51.5452+g()*.0052:51.532+g()*.03,la=moored?25.2945+g()*.0035:25.299+g()*.017;p=place(lo,la,moored?.5+(g()-.5)*.5:g()*TAU);const L=22+g()*8,sec=(x,w,y)=>[[x,y,-w],[x,y,w]],st=[[-.5,2.1,5.4],[-.38,3.1,4.3],[-.1,3.5,2.9],[.2,3.1,2.9],[.4,1.6,3.9],[.56,.15,5.6]],W=hex('#7a4a28'),W2=hex('#a8743f');
    for(let j=1;j<st.length;j++){const A=st[j-1],B2=st[j];for(const sd of [-1,1])quad([p.v(A[0]*L,A[2],sd*A[1]),p.v(B2[0]*L,B2[2],sd*B2[1]),p.v(B2[0]*L*.9,-.3,sd*B2[1]*.35),p.v(A[0]*L*.9,-.3,sd*A[1]*.35)],W,SOLID+.1);quad([p.v(A[0]*L,A[2]-.7,-A[1]),p.v(B2[0]*L,B2[2]-.7,-B2[1]),p.v(B2[0]*L,B2[2]-.7,B2[1]),p.v(A[0]*L,A[2]-.7,A[1])],W2,SOLID+.1)}
    p.box(-L*.3,0,L*.26,4.6,3.4,6.1,'#e9dcc0').pole([L*.08,2,0],[L*.12,15,0],.22,.12,'#5d3a20',5)}}
 }

 /* ---------- Hamad International Airport ---------- */
 function airport(){const G=window.GROUND;if(!G)return;const un=(a,s)=>{const o=[];let x=0,y=0;for(let i=s;i<a.length;i+=2){x+=a[i];y+=a[i+1];o.push([X(51.39+x/2/100650),Z(25.22+y/2/110800)])}return o};G.un=un;
  // terminal halls: glass walls under a vaulted roof that follows the outline
  G.term.forEach(t=>{let r=un(t,1);const main=t[0],h=(main?17:13)*M,rise=(main?17:9)*M;if(Math.hypot(r[0][0]-r[r.length-1][0],r[0][1]-r[r.length-1][1])<M)r.pop();{const q=[];r.forEach((p,i)=>{const n=r[(i+1)%r.length],l=Math.hypot(n[0]-p[0],n[1]-p[1])/M,m=Math.max(1,Math.round(l/9));for(let j=0;j<m;j++)q.push([p[0]+(n[0]-p[0])*j/m,p[1]+(n[1]-p[1])*j/m])});r=q}
   const [mx,mz]=mid(r);gap.push([mx,mz,70*M]);const n=r.length,f=area(r)>0?1:-1,W=r.map((p,i)=>{const A=r[(i+n-2)%n],B2=r[(i+2)%n],l=Math.hypot(B2[0]-A[0],B2[1]-A[1])||1,nx=-(B2[1]-A[1])/l*f,nz=(B2[0]-A[0])/l*f;let d=400*M;for(let j=0;j<n;j++){const E=r[j],Q=r[(j+1)%n],ex=Q[0]-E[0],ez=Q[1]-E[1],q=nx*ez-nz*ex;if(Math.abs(q)<1e-14)continue;const s=((E[0]-p[0])*ez-(E[1]-p[1])*ex)/q,u=((E[0]-p[0])*nz-(E[1]-p[1])*nx)/q;if(s>3*M&&u>=0&&u<=1)d=Math.min(d,s)}return [nx,nz,Math.min(d/2,70*M)]});
   const roof=hex('#dfe4e7'),rows=7,o=P.length/3,lip=3.2*M;band(r,0,r,h,hex('#9db3be'),TERMINAL+.4);let u=0;const us=r.map((p,i)=>{const q=r[(i+1)%n],v=u;u+=Math.hypot(q[0]-p[0],q[1]-p[1])/M;return v});
   for(let j=0;j<=rows;j++)for(let i=0;i<n;i++){const [nx,nz,w]=W[i],k=j/rows,d=-lip+(w+lip)*k,wv=main?Math.sin(us[i]/38)*2.4*M*Math.sin(k*1.57):0;const sl=Math.cos(k*1.57)*rise/w*1.57,l=Math.hypot(1,sl);vert(r[i][0]+nx*d,h+rise*Math.sin(k*1.57)+wv,r[i][1]+nz*d,-nx*sl/l,1/l,-nz*sl/l,roof,us[i],ROOF+.3)}
   for(let j=0;j<rows;j++)for(let i=0;i<n;i++){const A=o+0,q=(i+1)%n,s=A+n*4;I.push(s+j*n+i,s+j*n+q,s+(j+1)*n+q,s+j*n+i,s+(j+1)*n+q,s+(j+1)*n+i)}});
  // control tower: a tall stem with a crescent cab
  clear(51.60912,25.27479,12);const p=place(51.60912,25.27479);p.stack([[0,ell(20,8,8)],[60,ell(20,5,5)],[70,ell(20,6.5,6.5)],[74,ell(20,11,11)],[79,ell(20,12,12)]],'#e8e6e0',SOLID+.1,{smooth:true}).stack([[79,ell(20,10.5,10.5)],[84,ell(20,11.8,11.8)]],'#4f6470',TERMINAL+.2,{smooth:true}).stack([[84,ell(20,13,13)],[86,ell(20,12.5,12.5)]],'#f0eeea',SOLID+.1).pole([0,86,0],[0,96,0],.6,.2,'#ddd');
  // parked airliners at the stands
  const g=rng(17),near=[];G.park.forEach(q=>{if(g()<.34)return;const [A,B2]=un(q,0),d=Math.atan2(B2[1]-A[1],B2[0]-A[0]);if(near.some(e=>Math.hypot(e[0]-B2[0],e[1]-B2[1])<58*M))return;near.push(B2);liner(B2,d,g()<.55?1:.6)});
  function liner(at,d,sz){const cs=Math.cos(d),sn=Math.sin(d),L=64*sz,r=(sz>.8?3:2)*M,wh=hex('#f3f4f5'),gy=hex('#c3c8ce'),mr=hex('#6b1233'),dk=hex('#30353c'),pt=(x,y,z)=>new T.Vector3(at[0]+(x*cs-z*sn)*M*sz,y*M*sz,at[1]+(x*sn+z*cs)*M*sz);const o=P.length/3,n=10,sec=[[0,.05,-.9],[-1.5,.5,-.5],[-5,.93,-.1],[-9,1,0],[-44,1,0],[-54,.7,.7],[-64,.12,1.9]];
   sec.forEach(([x,k,cy])=>{for(let i=0;i<n;i++){const t=i/n*TAU,q=pt(x,5.6+cy+Math.cos(t)*3*k,Math.sin(t)*3*k),nx=0,ny=Math.cos(t),nz=Math.sin(t);vert(q.x,q.y,q.z,-nz*sn,ny,nz*cs,i>3&&i<7?gy:wh,0,SOLID+.1)}});for(let j=1;j<sec.length;j++)for(let i=0;i<n;i++){const q=(i+1)%n;I.push(o+(j-1)*n+i,o+(j-1)*n+q,o+j*n+q,o+(j-1)*n+i,o+j*n+q,o+j*n+i)}
   for(const s of [-1,1]){quad([pt(-20,4.6,s*2.6),pt(-33,4.6,s*2.6),pt(-41,7.2,s*30),pt(-38,7.2,s*30)],gy,SOLID+.1);quad([pt(-55,6.6,s*.8),pt(-61,6.6,s*.8),pt(-64,7.1,s*9.6),pt(-61,7.1,s*9.6)],gy,SOLID+.1);for(let i=0;i<8;i++){const t=i/8*TAU,t2=(i+1)/8*TAU,e=(x,k,q)=>pt(x,3+Math.cos(q)*k,s*10+Math.sin(q)*k);quad([e(-19,1.9,t),e(-19,1.9,t2),e(-25,1.5,t2),e(-25,1.5,t)],wh,SOLID+.1)}quad([pt(-19.6,1.4,s*8.4),pt(-19.6,4.6,s*8.4),pt(-19.6,4.6,s*11.6),pt(-19.6,1.4,s*11.6)],dk,SOLID+.1)}
   quad([pt(-49,8.2,0),pt(-59,8,0),pt(-62.5,17,0),pt(-58.5,17,0)],mr,SOLID+.1)}
 }

 /* ---------- ground: roads, taxiways, aprons, the runway ---------- */
 const gp=[],gg=[],ga=[],gk=[],gi=[],lanes=[],palms=[];
 const gv=(x,z,u,v,A,B2,k)=>{gp.push(x,0,z);gg.push(u,v);ga.push(A,B2);gk.push(k);return gk.length-1};
 const ribbon=(r,hw,ln,k)=>{let v=0,L=-1,Q=-1;for(let i=0;i<r.length;i++){const p=r[i],A=r[Math.max(0,i-1)],B2=r[Math.min(r.length-1,i+1)];let dx=0,dz=0;const l1=Math.hypot(p[0]-A[0],p[1]-A[1]),l2=Math.hypot(B2[0]-p[0],B2[1]-p[1]);if(l1){dx+=(p[0]-A[0])/l1;dz+=(p[1]-A[1])/l1}if(l2){dx+=(B2[0]-p[0])/l2;dz+=(B2[1]-p[1])/l2}const l=Math.hypot(dx,dz)||1;let m=Math.min(1.6,2/l*(l1&&l2?1:.5));dx/=l;dz/=l;v+=l1/M;const w=hw*M*m,s=gv(p[0]-dz*w,p[1]+dx*w,hw,v,hw,ln,k),t=gv(p[0]+dz*w,p[1]-dx*w,-hw,v,hw,ln,k);if(i)gi.push(L,Q,s,Q,t,s);L=s;Q=t}return v};
 const run={a:[51.6089012,25.2960631],b:[51.626784,25.2554639]};
 if(window.GROUND){const G=window.GROUND,seed=rng(5);
  G.apron.forEach(q=>{const r=G.un(q,0);r.pop();const o=gk.length;r.forEach(p=>gv(p[0],p[1],0,0,0,0,3));T.ShapeUtils.triangulateShape(r.map(p=>new T.Vector2(p[0],-p[1])),[]).forEach(t=>gi.push(o+t[0],o+t[1],o+t[2]))});
  G.taxi.forEach(q=>ribbon(G.un(q,1),Math.max(11,q[0]/2)+3,0,2));
  G.roads.forEach(q=>{const n=q[0]>>1,one=q[0]&1,r=G.un(q,1),w=n*1.8+.7,L=ribbon(r,w,one?-n:n,1);lanes.push({r,n,one,L});
   // palms line the wide roads near the sea
   if(n>=2&&seed()<.8){const [x,z]=r[0],lo=x/9.04+51.2,la=25.4-z/10;if(lo>51.505&&lo<51.62&&la<25.40){let left=8;for(let i=1;i<r.length;i++){const A=r[i-1],B2=r[i],l=Math.hypot(B2[0]-A[0],B2[1]-A[1])/M,dx=(B2[0]-A[0])/l,dz=(B2[1]-A[1])/l;for(;left<l;left+=17){const o=(w+3.4)*(one||seed()<.5?1:-1);palms.push(A[0]+dx*left+dz*o,(3.6+seed())*M,A[1]+dz*left-dx*o)}left-=l}}}});}
 {const A=[X(run.a[0]),Z(run.a[1])],B2=[X(run.b[0]),Z(run.b[1])],l=Math.hypot(B2[0]-A[0],B2[1]-A[1]),dx=(B2[0]-A[0])/l,dz=(B2[1]-A[1])/l,w=40,L=l/M,o=[];for(const [s,y] of [[1,0],[-1,0],[-1,L],[1,L]])o.push(gv(A[0]+dx*y*M-dz*s*w*M,A[1]+dz*y*M+dx*s*w*M,-s*w,y,0,L,4));gi.push(o[0],o[1],o[2],o[0],o[2],o[3]);run.dx=dx;run.dz=dz;run.L=L}

 const geo=(at,ix)=>{const g=new T.BufferGeometry();for(const k in at)g.setAttribute(k,new T.Float32BufferAttribute(at[k][0],at[k][1]));if(ix)g.setIndex(ix);return g};
 const G=geo({position:[P,3],normal:[N,3],color:[C,3],f:[F,2]},I),S={sm:{value:null},smM:{value:new T.Matrix4()},smOn:{value:0}},o={side:T.DoubleSide,extensions:{derivatives:true}},g=new T.Group(),add=(m,r)=>{m.renderOrder=r;m.frustumCulled=false;g.add(m);return m};
 const Q=k=>({uniforms:{...U,...S,...k},...o});
 add(new T.Mesh(geo({position:[gp,3],g:[gg,2],a:[ga,2],k:[gk,1]},gi),new T.ShaderMaterial({...Q(),vertexShader:GVS,fragmentShader:GFS,transparent:true,depthTest:false,depthWrite:false})),5);
 add(new T.Mesh(G,new T.ShaderMaterial({...Q(),vertexShader:SVS,fragmentShader:SFS,transparent:true,depthTest:false,depthWrite:false,stencilWrite:true,stencilRef:0,stencilFunc:T.EqualStencilFunc,stencilZPass:T.IncrementStencilOp})),8);
 const body=add(new T.Mesh(G,new T.ShaderMaterial({...Q(),vertexShader:CVS,fragmentShader:CFS,transparent:true})),13);

 /* traffic and palms are points, sized in metres */
 const px={value:800},PVS=(s,x='')=>`${x}uniform float px;varying vec3 w;varying float Z;varying vec3 K;void main(){w=position;K=vec3(1.);${x?'K=color;':''}vec4 q=viewMatrix*vec4(position,1.);Z=${s}*${M}*px/-q.z;gl_PointSize=clamp(Z,1.,300.);gl_Position=projectionMatrix*q;}`;
 const pt=c=>{const v=c.getContext('2d');v.translate(64,64);for(let i=0;i<13;i++){const t=-Math.PI*(i/12)*1.24+.38,l=48+(i%3)*5;v.strokeStyle=['#4d6b2c','#5f7d38','#3f5a26'][i%3];v.lineCap='round';for(let j=0;j<9;j++){const q=j/9;v.lineWidth=11*(1-q)+2;const e=u=>[Math.cos(t)*l*u,-14+Math.sin(t)*l*.62*u+u*u*26];v.beginPath();v.moveTo(...e(q));v.lineTo(...e(q+.12));v.stroke()}}v.strokeStyle='#7a6246';v.lineWidth=7;v.beginPath();v.moveTo(0,-12);v.lineTo(2,62);v.stroke();return new T.CanvasTexture(c)},cv=document.createElement('canvas');cv.width=cv.height=128;
 const PF=`precision highp float;varying vec3 w,K;varying float Z;uniform sampler2D tx;uniform vec3 sun,sunC,amb,haze,eye;uniform float near,far,dark;${TONE}void main(){`;
 if(palms.length)add(new T.Points(geo({position:[palms,3]}),new T.ShaderMaterial({uniforms:{...U,px,tx:{value:pt(cv)}},vertexShader:PVS('10.'),fragmentShader:PF+`vec4 t=texture2D(tx,vec2(gl_PointCoord.x,1.-gl_PointCoord.y));if(t.a<.35||Z<1.2)discard;vec3 c=t.rgb*(amb*1.1+sunC*.9*(1.2-gl_PointCoord.y*.5));gl_FragColor=vec4(air(tone(c),w,eye,sun,haze,sunC,near,far),t.a*smoothstep(1.2,3.,Z));}`,transparent:true})),14);
 let cars=null;const fleet=[];if(lanes.length){const q=rng(99),ok=lanes.filter(l=>l.L>160&&l.r[0][0]>X(51.49)),sum=ok.reduce((s,l)=>s+l.L*l.n,0),K=['#f4f4f2','#f4f4f2','#e6e6e4','#c9ccd0','#8c9196','#2a2d31','#8a2a2a','#d9b25a'].map(hex),ck=[];
  for(const l of ok){const cum=[0];for(let i=1;i<l.r.length;i++)cum.push(cum[i-1]+Math.hypot(l.r[i][0]-l.r[i-1][0],l.r[i][1]-l.r[i-1][1])/M);for(let j=0,n=Math.max(1,l.L*l.n/sum*3600|0);j<n;j++){const ln=q()*l.n|0,back=!l.one&&ln<l.n/2;fleet.push({r:l.r,cum,L:l.L,s:q()*l.L,v:(13+q()*9)*(back?-1:1),o:((ln+.5)*3.6-l.n*1.8)});const k=K[q()*K.length|0];ck.push(k.r,k.g,k.b)}}
  cars=add(new T.Points(geo({position:[new Array(fleet.length*3).fill(0),3],color:[ck,3]}),new T.ShaderMaterial({uniforms:{...U,px},vertexShader:PVS('4.6','attribute vec3 color;'),fragmentShader:PF+`if(Z<.7)discard;vec2 p=gl_PointCoord-.5;if(Z>5.&&abs(p.y)>.32)discard;vec3 c=K*(amb+sunC*.8);if(Z>5.&&abs(p.y+.06)<.1)c*=.3;c=mix(c,vec3(1.,.9,.7)*1.3,dark*.8);gl_FragColor=vec4(air(tone(c),w,eye,sun,haze,sunC,near,far),min(1.,Z*.55));}`,transparent:true})),13.5)}
 const drive=dt=>{if(!cars)return;const p=cars.geometry.attributes.position,A=p.array;fleet.forEach((f,i)=>{f.s=((f.s+f.v*dt)%f.L+f.L)%f.L;let j=f.j||1;while(j<f.cum.length-1&&f.cum[j]<f.s)j++;while(j>1&&f.cum[j-1]>f.s)j--;f.j=j;const a0=f.r[j-1],b0=f.r[j],l=f.cum[j]-f.cum[j-1]||1,k=(f.s-f.cum[j-1])/l,dx=(b0[0]-a0[0])/l,dz=(b0[1]-a0[1])/l;A[i*3]=a0[0]+(b0[0]-a0[0])*k-dz*f.o;A[i*3+1]=.9*M;A[i*3+2]=a0[1]+(b0[1]-a0[1])*k+dx*f.o});p.needsUpdate=true};drive(0);

 /* approach lights and PAPI, as a pilot sees them */
 const lp=[],lc=[],lz=[],lamp=(x,y,k,s=1)=>{lp.push(X(run.a[0])+(run.dx*y-run.dz*x)*M,.6*M,Z(run.a[1])+(run.dz*y+run.dx*x)*M);lc.push(...k);lz.push(s)};
 for(let i=1;i<=30;i++)for(let j=-2;j<=2;j++)lamp(j*1.1,-i*30,[1,.95,.8],1);for(let i=1;i<=9;i++)for(const s of [-1,1])for(let j=0;j<3;j++)lamp(s*(11+j*1.5),-i*30,[1,.16,.1],.8);for(let j=-14;j<=14;j++)if(Math.abs(j)>3)lamp(j*2.2,-300,[1,.95,.8],1);
 for(let j=-12;j<=12;j++)lamp(j*2.5,-3,[.2,1,.45],1);for(let y=0;y<run.L;y+=60)for(const s of [-1,1])lamp(s*31.5,y,y>run.L-600?[1,.7,.2]:[1,.95,.82],.8);for(let y=15;y<run.L;y+=30)lamp(0,y,[1,1,.95],.5);
 const papi=lz.length;for(let i=0;i<4;i++)lamp(45+i*9,400,[1,1,1],2.2);
 const lights=add(new T.Points(geo({position:[lp,3],color:[lc,3],z:[lz,1]}),new T.ShaderMaterial({uniforms:{...U,px},vertexShader:`attribute vec3 color;attribute float z;uniform float px;varying vec3 K;varying float D;void main(){K=color;vec4 q=viewMatrix*vec4(position,1.);D=-q.z;gl_PointSize=clamp(1.5*${M}*px*z/-q.z,1.6*z,7.*z);gl_Position=projectionMatrix*q;}`,fragmentShader:`precision highp float;varying vec3 K;varying float D;uniform float dark;void main(){float r=length(gl_PointCoord-.5)*2.;gl_FragColor=vec4(mix(K,vec3(1.),.35*(1.-smoothstep(0.,.5,r))),(1.-smoothstep(.3,1.,r))*(.75+.25*dark)*(1.-smoothstep(.6,1.5,D)));}`,transparent:true,depthTest:false,depthWrite:false})),7);

 /* sun shadows on the buildings themselves: one map, moved between the parts of the city worth looking at */
 let rt=null,last={x:1e9,z:0,sx:0,on:false};const scn=new T.Scene(),dm=new T.Mesh(G,new T.ShaderMaterial({vertexShader:DVS,fragmentShader:DFS,side:T.DoubleSide})),oc=new T.OrthographicCamera(-1,1,1,-1,.01,2);dm.frustumCulled=false;scn.add(dm);
 const spots=[[51.529,25.323],[51.5475,25.369],[51.5335,25.387],[51.5065,25.4175],[51.4904,25.4209],[51.5445,25.2905],[51.613,25.266],[51.447,25.263],[51.437,25.314]].map(q=>[X(q[0]),Z(q[1])]);
 const shadows=eye=>{const u=U.sun.value;let q=null,d=1e9;spots.forEach(s=>{const e=Math.hypot(s[0]-eye.x,s[1]-eye.z);if(e<d-(q&&last.x===q[0]?.03:0)){d=e;q=s}});if(d>3||U.dark.value>.9){S.smOn.value=0;return}
  if(last.on&&last.x===q[0]&&last.z===q[1]&&Math.abs(last.sx-u.x)<.012)return;last={x:q[0],z:q[1],sx:u.x,on:true};if(!rt)rt=new T.WebGLRenderTarget(SZ,SZ,{minFilter:T.NearestFilter,magFilter:T.NearestFilter});
  const w=1500*M;oc.left=-w;oc.right=w;oc.top=w;oc.bottom=-w;oc.near=.1;oc.far=.9;oc.position.set(q[0],0,q[1]).addScaledVector(u,.5);oc.up.set(0,1,0);oc.lookAt(q[0],0,q[1]);oc.updateProjectionMatrix();oc.updateMatrixWorld();
  const t=R.getRenderTarget(),cc=R.getClearColor(new T.Color()).clone(),ca=R.getClearAlpha();R.setRenderTarget(rt);R.setClearColor('#fff',1);R.clear();R.render(scn,oc);R.setRenderTarget(t);R.setClearColor(cc,ca);S.sm.value=rt.texture;S.smM.value.multiplyMatrices(oc.projectionMatrix,oc.matrixWorldInverse);S.smOn.value=1};
 g.userData={run,lights,update(cam,h,dt){px.value=h*R.getPixelRatio()/(2*Math.tan(cam.fov*Math.PI/360));drive(dt);shadows(cam.position);
  // PAPI: white above its angle, red below; two of each is on the glide path
  const A=[X(run.a[0])+run.dx*400*M,Z(run.a[1])+run.dz*400*M],an=Math.atan2(cam.position.y,Math.hypot(cam.position.x-A[0],cam.position.z-A[1]))*57.3,cl=lights.geometry.attributes.color;for(let i=0;i<4;i++){const w=an>3.5-i*.33;cl.setXYZ(papi+i,1,w?1:.1,w?.95:.08)}cl.needsUpdate=true},
  stats:{verts:P.length/3,palms:palms.length/3,cars:fleet.length}};
 return g}
return {M,build,TONE}})();
