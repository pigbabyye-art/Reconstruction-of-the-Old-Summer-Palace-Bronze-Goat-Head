'use strict';
// Column-major, right handed, +Y up. The GLB already stores the final object space.
const {sin,cos,PI,abs,min,max,sqrt,exp}=Math;
const clamp=(x,a,b)=>min(b,max(a,x)), add=(a,b)=>a.map((v,i)=>v+b[i]), sub=(a,b)=>a.map((v,i)=>v-b[i]);
const mul=(a,k)=>a.map(v=>v*k), mix=(a,b,t)=>add(mul(a,1-t),mul(b,t));
const dot=(a,b)=>a.reduce((d,x,i)=>d+x*b[i],0),unit=a=>mul(a,1/(Math.hypot(...a)||1));
const cross=([x,y,z],[l,m,n])=>[y*n-z*m,z*l-x*n,x*m-y*l];
const I=[1,0,0,0, 0,1,0,0, 0,0,1,0, 0,0,0,1];
const mm=(a,b)=>b.map((_,i)=>{const r=i%4,c=i-r;return a[r]*b[c]+a[4+r]*b[c+1]+a[8+r]*b[c+2]+a[12+r]*b[c+3]});
function camera(eye,focus,aspect,h,orthographic,near=.025,far=16){
 const z=unit(sub(eye,focus)),x=unit(cross([0,1,0],z)),y=cross(z,x),f=2*(orthographic?1:Math.hypot(...sub(eye,focus)))/h;
 const view=[x[0],y[0],z[0],0, x[1],y[1],z[1],0,x[2],y[2],z[2],0,-dot(x,eye),-dot(y,eye),-dot(z,eye),1];
 const projection=[f/aspect,0,0,0, 0,f,0,0, 0,0,orthographic?2/(near-far):(far+near)/(near-far),orthographic?0:-1, 0,0,orthographic?(far+near)/(near-far):2*far*near/(near-far),orthographic?1:0];
 return mm(projection,view);
}
function localMatrix(node){
 if(node.matrix)return node.matrix;
 const [a,b,c,w]=node.rotation||[0,0,0,1],s=node.scale||[1,1,1],t=node.translation||[0,0,0];
 return [1-2*(b*b+c*c),2*(a*b+c*w),2*(a*c-b*w),0,2*(a*b-c*w),1-2*(a*a+c*c),2*(b*c+a*w),0,2*(a*c+b*w),2*(b*c-a*w),1-2*(a*a+b*b),0,...t,1].map((v,i)=>i<12?v*s[i>>2]:v);
}
function unpack(source){
 const decoded=atob(source),bytes=new Uint8Array(decoded.length);
 for(let i=0;i<bytes.length;i++)bytes[i]=decoded.charCodeAt(i);
 const view=new DataView(bytes.buffer),length=view.getUint32(12,true);
 const doc=JSON.parse(new TextDecoder().decode(bytes.subarray(20,20+length))), base=28+length;
 const geometries=[],bounds={};
 const accessor=id=>{
  const a=doc.accessors[id],v=doc.bufferViews[a.bufferView],w={SCALAR:1,VEC3:3}[a.type];
  const Type={5121:Uint8Array,5123:Uint16Array,5125:Uint32Array,5126:Float32Array}[a.componentType];
  if(!w||!Type||v.byteStride&&v.byteStride!==w*Type.BYTES_PER_ELEMENT) throw Error('GLB 需要非交错索引、坐标与法线');
  return new Type(bytes.buffer,base+(v.byteOffset||0)+(a.byteOffset||0),a.count*w);
 };
 function visit(index,m,group){
  const node=doc.nodes[index],world=mm(m,localMatrix(node));
  const tag=node.extras?.part||node.name?.match(/R[01]\d/)?.[0]||group;
  if(node.mesh!==undefined&&tag){
   const id=+tag.slice(1),box=bounds[id]??={lo:[99,99,99],hi:[-99,-99,-99]};
   for(const prim of doc.meshes[node.mesh].primitives){
    const P=accessor(prim.attributes.POSITION),N=accessor(prim.attributes.NORMAL),indices=accessor(prim.indices);
    const a=world.slice(0,3),b=world.slice(4,7),c=world.slice(8,11);
    const normal=[...cross(b,c),...cross(c,a),...cross(a,b)];
    const pos=new Float32Array(P.length),norm=new Float32Array(P.length);
    for(let i=0;i<P.length;i+=3){
     for(let j=0;j<3;j++){
      const v=world[j]*P[i]+world[4+j]*P[i+1]+world[8+j]*P[i+2]+world[12+j];
      pos[i+j]=v;box.lo[j]=min(box.lo[j],v);box.hi[j]=max(box.hi[j],v);
      norm[i+j]=normal[j]*N[i]+normal[3+j]*N[i+1]+normal[6+j]*N[i+2];
     }
    }
    const mat=doc.materials[prim.material],p=mat.pbrMetallicRoughness;
    geometries.push({id,pos,norm,indices,color:p.baseColorFactor.slice(0,3),metal:p.metallicFactor??1,rough:p.roughnessFactor??1,name:mat.name});
   }
  }
  for(const child of node.children||[])visit(child,world,tag);
 }
 for(const node of doc.scenes[doc.scene||0].nodes)visit(node,I,null);
 if(!geometries.length)throw Error('未找到分部网格');
 return {geometries,bounds};
}
function hornDemo(h){
 const design=([x,y,z])=>[(x-400)*.002,(1000-y)*.002,(400-z)*.002];
 const C=h.controls.map(design),rings=h.rings.map(r=>r.map(design)),n=h.sides;
 function evaluate(t){
  // The same cubic as horns.py, here evaluated geometrically.
  let p=C;while(p.length>1)p=p.slice(1).map((v,i)=>mix(p[i],v,t));return p[0];
 }
 const centers=rings.map((_,i)=>evaluate(i/h.sections));
 const mesh=[],edges=[],normals=[];
 rings.forEach((row,i)=>row.forEach((p,j)=>{
  const next=(j+1)%n,k=i*n+j;
  normals.push(...unit(sub(p,centers[i])));
  if(i){mesh.push(k-n,(i-1)*n+next,k,k,(i-1)*n+next,i*n+next)}
  edges.push(k,i*n+next);
 }));
 const lines=(points,indices)=>({pos:new Float32Array(points.flat()),indices:new Uint16Array(indices)});
 return {
  spine:lines(centers,centers.flatMap((p,i)=>i?[i-1,i]:[])),
  handles:lines(C,[0,1,1,2,2,3]),dots:lines(C,[0,1,2,3]),
  rings:lines(rings.flat(),edges),
  skin:{...lines(rings.flat(),mesh),norm:new Float32Array(normals),color:[.4,.155,.055],metal:.75,rough:.358,id:2},
  steps:h.sections,n
 };
}


// Offsets are in virtual display units. R04 is surface detail and stays with R01.
const offsets=[[0,0,0],[0,.36,0],[0,.54,0],[0,.36,-.1],[0,.36,0],[0,.25,0],
 [0,.14,0],[0,.14,.12],[0,.14,.36],[0,.14,0],[0,.045,0],[0,-.035,0],[0,-.13,0]];
