// Artistic surface response for the historical working-period hypothesis.
// All color anchors below are 8-bit sRGB. No number is an elemental percentage.
float cast_relief(V P,int id,float coat,float mask){
 V p=rotate3(P);float grain=noise(p*655.f)*.000050f+noise(P*285.f)*.000066f+noise(p*96.f)*.000098f;
 float cast=0;
 if((id==2||id==23)&&mask>.001f){
  // Short rounded wax-model strokes, flowing from the brows towards the nose.
  float u=P.x,v=P.y-.70f*(P.z-1.64f),w=.70f*P.y+(P.z-1.64f);
  if(id==23){v=P.y;w=P.z;}
  V q={u*600.f,v*554.f,w*75.f};
  q.x+=1.29f*noise(P*29.f)+.53f*noise(P*91.f)+.25f*noise(P*180.f);
  q.y+=1.5f*noise(p*32.f)+.59f*noise(p*97.f)+.27f*noise(p*160.f);
  float ridge=step(-.27f,.68f,noise(q)+.3f*noise(q*1.54f));
  cast=(ridge-.48f)*.000215f*mask;
 }
 if(id==9||id==10){
  float axial=P.z+.42f*fabsf(P.x)+.31f*P.y;
  cast=.000076f*noise({P.x*32,P.y*29,axial*189+noise(p*55.f)*.56f})+.000084f*noise({P.x*202,P.y*305,P.z*55});
 }
 return (.78f*grain+cast)*coat;
}
float stone_relief(V p){
 return .000125f*noise(p*157.f)+.000181f*noise(rotate3(p)*347.f)+.000123f*noise(p*513.f)+.000223f*noise(rotate3(p)*51.f);
}
Finish material(Sample s,bool alt){
 V p=s.p,r=rotate3(p);
 float pit=1.f-s.ao;
 float ao=1.f-.78f*pit;
 bool held=s.m==8;
 if(s.group==0||(alt&&!held)){
  bool eye=s.m==0||s.m==2,dark=s.m==6;
  float crest=step(9,75,s.bend),cavity=step(-4,-64,s.bend);
  float l=fb(r*13.2f),cloud=fb(p*37.f),m=noise(r*155.f),f=noise(p*417.f),dust=noise(r*822.f);
  float aged=sat(.43f+.28f*l+.18f*cloud+.11f*m+.10f*f+.04f*dust+.64f*pit+.19f*cavity-.25f*crest);
  float polished=sat(.18f+.54f*crest+.19f*l+.23f*noise(p*80.f)+.15f*f-.38f*pit);
  float wax=(s.id==2?step(1.50,1.578,p.z):.48f);
  if(s.id==2)wax*=1-.62f*step(.10,.175,-p.y)*step(1.62,1.57,p.z);
  float oxide=step(.42f,.92f,aged+.08f*noise(r*300));
  V col=mix({135,91,78},{73,47,45},aged);
  col=mix(col,{58,48,46},oxide*.54f);
  col=mix(col,{205,147,115},polished*.44f);
  col=col+V{12,9,8}*(m*.46f+f*.70f+dust*.51f);
  col=col*(1-.34f*pit);
  if(s.m==3)col=col*.95f;
  if(s.m==4)col=col*.83f;
  if(s.m==5)col=col*1.04f;
  if(s.m==0)col=col*.76f;
  if(s.m==2)col=col*.46f;
  if(dark)col=col*.32f;
  float rough=clamp(.333f+.182f*aged+.054f*pit-.072f*polished+.035f*f+.030f*dust,.235f,.64f);
  float met=clamp(.962f-.24f*oxide-.059f*pit+.018f*f,.59f,.985f);
  if(eye)rough=.23f+.065f*aged;
  if(dark)rough=.51f;
  float detail=eye?.29f:dark?.40f:1.f;
  const float d=.00037f;
  auto slope=[&](V dir){return (cast_relief(p-dir*d,s.id,detail,wax)-cast_relief(p+dir*d,s.id,detail,wax))/(2*d);};
  return {col,ao,rough,met,unit({slope(s.t),slope(s.b),1})};
 }
 // Fine dolomitic marble. Inclined strata flow continuously around the plinth.
 bool base=s.group==2;
 V q=base?V{p.x*1.8f,p.y*1.8f,p.z*9.1f+p.x*.87f-p.y*.63f}:V{p.x*2.6f,p.y*2.4f,p.z*6.6f+p.x*1.26f+p.y*.68f};
 float large=fb(q)+.45f*fb(r*5.4f),patch=fb(r*19.3f),cloud=fb(p*49.f);
 float crystal=noise(p*388.f),grain=noise(r*233.f),spark=noise(r*733.f);
 float bend=step(3,34,s.bend);
 float bands=q.z+.39f*fb(p*3.9f)+.077f*patch+.024f*cloud+.006f*grain;
 float line=1.f-step(.022f,.175f,fabsf(sinf(3.34f*bands+.27f)));
 line*=.12f+.88f*step(-.7f,.62f,fb(r*7.f)+.45f*patch);
 float wisps=step(.33f,.93f,fb({q.x*4,q.y*4,bands*7.7f})+.37f*cloud);
 float fleck=step(.65f,.93f,crystal+.29f*grain);
 float veil=step(.13f,.9f,.50f*large+.59f*patch+.38f*cloud+.15f*grain);
 V col=base?V{205,202,194}:V{213,210,201};
 col=col+V{1,1,1}*(large*10+patch*8+cloud*7+grain*8+crystal*11+spark*8-22*fleck+4*bend);
 col=col-V{26,23,19}*((line*.86f+wisps*.63f+veil*.73f)*(base?1.f:.70f));
 col=col+V{3,1,-3}*fb(p*8.4f);
 col=col-V{26,30,33}*pit;
 float rough=clamp(.525f+pit*.095f-.056f*bend+.042f*patch+.064f*grain+.061f*crystal+.048f*spark,.36f,.78f);
 if(held){col=V{183,164,135}+V{7,6,6}*(grain+patch+spark)-V{28,27,24}*pit;rough=.465f+.053f*grain;}
 const float d=.00064f;
 auto slope=[&](V dir){return (stone_relief(p-dir*d)-stone_relief(p+dir*d))/(2*d)*(held?.42f:base?1.f:.77f);};
 return {col,ao,rough,0,unit({slope(s.t),slope(s.b),1})};
}
