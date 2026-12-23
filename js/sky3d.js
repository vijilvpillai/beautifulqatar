/* Sky and clouds for the flight: a scattering-style sky dome, and a cloud layer with real depth that the aircraft descends through. */
window.SKY3D=(()=>{
const T=window.THREE,LOW=.105,TOP=.285; // cloud base and highest tops: about 1.2 km and 3.2 km
const DVS=`varying vec3 w;void main(){vec4 p=modelMatrix*vec4(position,1.);w=p.xyz;gl_Position=projectionMatrix*viewMatrix*p;}`;
const DFS=`precision highp float;varying vec3 w;uniform vec3 eye,haze,sun,sunC,amb;uniform float dark,t,cloud;uniform sampler2D cl;
void main(){vec3 d=normalize(w-eye);float y=max(d.y,0.),g=max(dot(d,sun),0.),hi=clamp(eye.y,0.,1.);
 vec3 zen=mix(mix(vec3(.17,.37,.70),vec3(.06,.17,.44),hi),vec3(.012,.018,.06),dark),mid=mix(vec3(.46,.66,.86),vec3(.05,.06,.16),dark);
 // thick air at the horizon, thin overhead; it warms towards the sun
 float air=exp(-y*(5.2+hi*5.));vec3 c=mix(zen,mid,exp(-y*2.4)*.85);c=mix(c,haze+sunC*.10*pow(g,3.),air);
 c+=sunC*(1.-dark)*(pow(g,6.)*.10+pow(g,48.)*.26+pow(g,420.)*.9+smoothstep(.99985,.99992,g)*4.);
 if(d.y>.02&&dark<.95){vec2 q=d.xz/(d.y+.10)*.16+eye.xz*.01;float a=texture2D(cl,q*vec2(.55,1.7)+t*.0004).r,b=texture2D(cl,q*vec2(2.1,5.5)).r;float k=smoothstep(.50,.95,a*.72+b*.34)*smoothstep(.02,.22,d.y);c=mix(c,haze*.55+sunC*.55+amb*.35,k*.40*(1.-dark)*min(1.,.4+cloud));}
 float s=fract(sin(dot(floor(d.xz/(.3+d.y)*140.),vec2(12.9,78.2)))*43758.5);c+=step(.9965,s)*dark*y*1.4;
 float n=fract(sin(dot(gl_FragCoord.xy,vec2(12.9,78.2)))*43758.5);gl_FragColor=vec4(c+(n-.5)/255.,1.);}`;
function dome(U){const m=new T.Mesh(new T.SphereGeometry(120,48,32),new T.ShaderMaterial({side:T.BackSide,depthWrite:false,depthTest:false,uniforms:U,vertexShader:DVS,fragmentShader:DFS}));m.renderOrder=-5;m.frustumCulled=false;return m}

/* clouds: drawn small into their own picture, then laid over the scene */
const QVS=`varying vec2 u;void main(){u=uv;gl_Position=vec4(position.xy,0.,1.);}`;
const CFS=steps=>`precision highp float;varying vec2 u;uniform mat4 pi,cw;uniform vec3 eye,sun,sunC,amb,haze;uniform float cs0,t,near,far,dark,cloud;uniform sampler2D cl,nz;
float noise(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);vec2 q=(i.xy+vec2(37.,17.)*i.z)+f.xy;vec2 r=texture2D(nz,(q+.5)/256.).yx;return mix(r.x,r.y,f.z);}
float dens(vec3 p,float fine){float h=(p.y-${LOW.toFixed(3)})/${(TOP-LOW).toFixed(3)};if(h<0.||h>1.)return 0.;
 float a=texture2D(cl,p.xz*cs0+vec2(t*.0016,t*.0009)).r;float k=smoothstep(.70-.16*cloud,.98-.10*cloud,a);if(k<=0.)return 0.;
 vec3 q=p*17.+vec3(t*.02,0.,0.);float n=noise(q)*.55+noise(q*2.3)*.28;if(fine>.5)n+=noise(q*5.7)*.13+noise(q*13.)*.06;else n+=.095;
 float top=.18+.82*k;float d=k*1.05+.10-h/top*.62-(1.-n)*.95+.24;return clamp(d*smoothstep(0.,.07,h)*2.2,0.,1.);}
void main(){vec4 v=pi*vec4(u*2.-1.,.5,1.);vec3 d=normalize(mat3(cw)*(v.xyz/v.w));float a=(${LOW.toFixed(3)}-eye.y)/d.y,b=(${TOP.toFixed(3)}-eye.y)/d.y;float t0=max(min(a,b),0.),t1=min(max(a,b),t0+7.);
 if(t1<=0.||t0>16.||cloud<.02){gl_FragColor=vec4(0.);return;}
 float j=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))));float g=dot(d,sun),ph=.55+.9*pow(max(g,0.),6.)+.22*pow(max(-g,0.),2.);
 float T0=1.,pt=t0,zd=0.,zw=0.;vec3 L=vec3(0.);vec3 up=amb*.95+haze*.30+vec3(.03,.045,.07)*(1.-dark);
 for(int i=0;i<${steps};i++){float s=(float(i)+j)/${steps}.;float x=t0+(t1-t0)*mix(s,s*s,.75);float dt=x-pt;pt=x;vec3 p=eye+d*x;float D=dens(p,x<3.?1.:0.);
  if(D>.01){float o=dens(p+sun*.012,0.)+dens(p+sun*.032,0.)*1.5+dens(p+sun*.07,0.)*2.;float h=(p.y-${LOW.toFixed(3)})/${(TOP-LOW).toFixed(3)};
   float lt=exp(-o*.75)*.85+exp(-o*.18)*.28;vec3 c=sunC*lt*ph*1.12+up*(.50+.40*h);float al=1.-exp(-D*max(dt,.0015)*42.);L+=T0*al*c;zd+=T0*al*x;zw+=T0*al;T0*=1.-al;if(T0<.02)break;}}
 float A=1.-T0;if(zw>0.){float z=zd/zw,f=smoothstep(near,far,z)*.9;f=max(f,1.-exp(-z*z/(far*far)*2.2));L=mix(L,haze*A,f);A*=1.-smoothstep(9.,16.,z);L*=1.-smoothstep(9.,16.,z);}
 gl_FragColor=vec4(L,A);}`;
function clouds(U,R){
 const n=256,d=new Uint8Array(n*n*4),r=new Uint8Array(n*n);let s=1234;for(let i=0;i<n*n;i++)r[i]=(s=s*16807%2147483647)&255;
 for(let y=0;y<n;y++)for(let x=0;x<n;x++){const i=(y*n+x)*4;d[i]=r[y*n+x];d[i+1]=r[((y-17+n)%n)*n+(x-37+n)%n];d[i+3]=255}
 // red holds the next slice of the same noise, so that one look-up reads two layers
 const nz=new T.DataTexture(d,n,n,T.RGBAFormat);nz.wrapS=nz.wrapT=T.RepeatWrapping;nz.magFilter=nz.minFilter=T.LinearFilter;nz.needsUpdate=true;
 const rt=new T.WebGLRenderTarget(4,4,{minFilter:T.LinearFilter,magFilter:T.LinearFilter,depthBuffer:false}),own={pi:{value:new T.Matrix4()},cw:{value:new T.Matrix4()},nz:{value:nz}},mats={},mat=k=>mats[k]||(mats[k]=new T.ShaderMaterial({uniforms:{...U,...own},vertexShader:QVS,fragmentShader:CFS(k),depthTest:false,depthWrite:false}));
 const sc=new T.Scene(),q=new T.Mesh(new T.PlaneGeometry(2,2),mat(72)),cam=new T.Camera();q.frustumCulled=false;sc.add(q);
 const over=new T.Mesh(new T.PlaneGeometry(2,2),new T.ShaderMaterial({uniforms:{tx:{value:rt.texture},px:{value:new T.Vector2()}},vertexShader:QVS,fragmentShader:`precision highp float;varying vec2 u;uniform sampler2D tx;uniform vec2 px;void main(){vec4 c=texture2D(tx,u)*.25;for(int i=0;i<4;i++){float s=i<2?1.:-1.;c+=texture2D(tx,u+px*(i==0||i==2?vec2(s*1.5,.5*s):vec2(-.5*s,s*1.5)))*.125;c+=texture2D(tx,u+px*(i==0||i==2?vec2(s*2.2,-1.8*s):vec2(1.8*s,s*2.2)))*.0625;}gl_FragColor=c;}`,transparent:true,depthTest:false,depthWrite:false,blending:T.CustomBlending,blendSrc:T.OneFactor,blendDst:T.OneMinusSrcAlphaFactor}));over.frustumCulled=false;over.visible=false;
 // level 2 = full, 1 = lighter, 0 = off (the flat puffs are used instead)
 return {mesh:over,level:2,render(main,W,H){const k=this.level;over.visible=k>0;if(!k)return;const z=k>1?.5:.36,w=Math.max(2,W*z|0),h=Math.max(2,H*z|0);if(rt.width!==w||rt.height!==h)rt.setSize(w,h);over.material.uniforms.px.value.set(1/w,1/h);q.material=mat(k>1?72:32);own.pi.value.copy(main.projectionMatrixInverse);own.cw.value.copy(main.matrixWorld);over.renderOrder=main.position.y>LOW?14.5:11;
  const o=R.getRenderTarget();R.setRenderTarget(rt);R.render(sc,cam);R.setRenderTarget(o)}}}
return {dome,clouds,LOW,TOP}})();
