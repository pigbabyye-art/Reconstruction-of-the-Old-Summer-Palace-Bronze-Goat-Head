 vec3 key(vec3 n,vec3 v,vec3 l,vec3 f0,float r,vec3 albedo,float metal){
   // GGX / Schlick with a nonzero minimum light size.
   vec3 h=normalize(v+l);
   float nv=clamp(dot(n,v),.01,1.),nl=max(dot(n,l),0.),nh=clamp(dot(n,h),0.,1.);
   float a=r*r,b=a*a,d=nh*nh*(b-1.)+1.,k=.5*a;
   vec3 F=f0+(1.-f0)*pow(1.-clamp(dot(h,v),0.,1.),5.);
   vec3 spec=F*b/(4.*d*d*mix(nv,1.,k)*mix(nl,1.,k));
   return (albedo*(1.-metal)*(1.-F)+spec)*nl;
 }
 float panel(vec3 w,vec3 axis,vec2 size,float blur){
   // Area of a virtual softbox on the reflection hemisphere.
   vec3 c=normalize(axis),right=normalize(cross(vec3(0,1,0),c)),up=cross(c,right);
   vec2 d=abs(vec2(dot(w,right),dot(w,up)));
   vec2 edges=1.-smoothstep(size-blur,size+blur,d);
   return edges.x*edges.y*smoothstep(.10,.66,dot(c,w));
 }
 vec3 room(vec3 w,float r){
   float blur=.04+.52*r*r;
   vec3 env=mix(vec3(.19,.148,.12),vec3(.53,.64,.72),smoothstep(-.5,.8,w.y));
   env*=1.-.69*(1.-smoothstep(.06,.11+blur,abs(w.y+.19)));
   env+=vec3(2.8,2.52,2.18)*panel(w,vec3(-1.1,.56,.30),vec2(.24,.58),blur);
   env+=vec3(1.45,1.65,1.80)*panel(w,vec3(.93,.43,.15),vec2(.14,.47),blur);
   env+=vec3(.97,1.08,1.22)*panel(w,vec3(-.11,.93,-.41),vec2(.80,.33),blur);
   env+=vec3(.75,.57,.41)*panel(w,vec3(-.27,-.62,.69),vec2(.45,.17),blur);
   return mix(env,vec3(.56,.54,.51),r*r*.88);
 }
 vec3 display(vec3 x){
   // Soft shoulder before linear RGB to sRGB conversion.
   vec3 d=max(x-.55,vec3(0.));
   vec3 y=min(x,vec3(.55))+.45*d/(.45+d);
   return mix(12.92*y,1.055*pow(max(y,vec3(0.)),vec3(1./2.4))-.055,step(vec3(.0031308),y));
 }
 void main(){
   if(plane>.5){
    float shadow=1.-visibility(world,vec3(0,1,0));
    float r=length(world.xz*vec2(1.,1.12));
    float edge=1.-smoothstep(.48,1.54,r);
    outColor=vec4(.017,.035,.03,edge*(.22+.42*shadow+.33*exp(-r*r*2.)));
    return;
   }
   vec3 normal=normalize(N),n=normal,v=ortho?viewDir:normalize(eye-world);
   vec3 albedo=base;
   float r=roughness,m=metallic,ao=1.;
   if(mapped){
    albedo*=texture(pigment,st).rgb;
    vec3 maps=texture(surfaceData,st).rgb;
    r*=maps.g;
    m*=maps.b;
    ao=mix(1.,texture(ambientData,st).r,aoPower);
    vec3 detail=texture(relief,st).xyz*2.-1.;
    detail.xy*=reliefScale;
    vec3 t=normalize(T.xyz-normal*dot(T.xyz,normal));
    vec3 b=cross(normal,t)*sign(T.w);
    n=normalize(mat3(t,b,normal)*detail);
   }
   r=clamp(r,.07,1.);
   vec3 f0=mix(vec3(.042),albedo,m);
   float s=visibility(world,normal),nv=clamp(dot(n,v),0.,1.);
   vec3 c=key(n,v,light,f0,sqrt(r*r+.107),albedo,m)*vec3(1.18,1.10,.99)*power*s;
   c+=key(n,v,normalize(vec3(.86,.26,.74)),f0,max(.57,r),albedo,m)*vec3(.20,.228,.27);
   c+=key(n,v,normalize(vec3(.74,.82,-1.)),f0,max(.46,r),albedo,m)*vec3(.69,.79,.85);
   c*=mix(.74,1.,ao);
   vec3 R=reflect(-v,n);
   float sky=.5+.5*n.y;
   vec3 F=f0+(max(vec3(1.-r),f0)-f0)*pow(1.-nv,5.);
   vec3 reflected=room(R,r)*F*(1.-.38*r*r);
   vec3 fill=albedo*(1.-m)*mix(vec3(.145,.122,.107),vec3(.34,.39,.43),sky);
   c+=(reflected+fill)*ao;
   c*=mix(.80,1.,s)*mix(.64,1.,smoothstep(0.,.08,world.y));
   c+=vec3(.105,.052,.015)*highlight;
   outColor=vec4(display(max(c,vec3(0.))),1.);
 }
