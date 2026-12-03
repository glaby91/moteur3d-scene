import * as T from 'three';
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';
import {GLTFExporter} from 'three/addons/exporters/GLTFExporter.js';
export function buildHydra(){
 const scene=new T.Scene();scene.name='CSE HYDRA-00-ALPHA';scene.background=new T.Color(0x151c20);
 const P=(c,r=.5,m=0,e=0)=>new T.MeshStandardMaterial({color:c,roughness:r,metalness:m,emissive:e,emissiveIntensity:e?1.1:0});
 const M={concrete:P(0x8c9390,.83),ceramic:P(0xd2d8ca,.32),bronze:P(0x9b7751,.32,.78),steel:P(0x7d939a,.31,.8),dark:P(0x243b3d,.48,.28),red:P(0x8b2928,.55),floor:P(0x627779,.37,.15),gold:P(0xe4c68e,.42,0,0xffbb66),cyan:P(0x7cd9e5,.28,0,0x24b9d1),leaf:P(0x476d37,.83),leaf2:P(0x779348,.8),soil:P(0x39362b,.95),glass:new T.MeshPhysicalMaterial({color:0x9cdbdf,roughness:.16,metalness:0,transparent:true,opacity:.16,depthWrite:false,side:T.DoubleSide})};
 const groups={};function group(n){if(!groups[n]){const g=new T.Group();g.name=n;scene.add(g);groups[n]=g}return groups[n]}
 function mesh(g,n,geo,m,p=[0,0,0]){const o=new T.Mesh(geo,m);o.name=n;o.position.set(...p);o.castShadow=true;o.receiveShadow=true;group(g).add(o);return o}
 function box(g,n,p,s,m,r=0){return mesh(g,n,r?new RoundedBoxGeometry(...s,2,r):new T.BoxGeometry(...s),m,p)}
 function tube(g,n,pts,r,m){const path=new T.CatmullRomCurve3(pts.map(p=>new T.Vector3(...p)));return mesh(g,n,new T.TubeGeometry(path,Math.max(24,Math.ceil(path.getLength()*6)),r,16,false),m)}
 const polar=(r,a,y)=>[r*Math.cos(a),y,r*Math.sin(a)];
 function ring(g,n,r,y,t,m){const o=mesh(g,n,new T.TorusGeometry(r,t,12,256),m,[0,y,0]);o.rotation.x=Math.PI/2;return o}
 function annulus(g,n,r1,r2,y,h,m){const s=new T.Shape();s.absarc(0,0,r2,0,Math.PI*2,false);const hole=new T.Path();hole.absarc(0,0,r1,0,Math.PI*2,true);s.holes.push(hole);const o=mesh(g,n,new T.ExtrudeGeometry(s,{depth:h,bevelEnabled:false,curveSegments:128}),m,[0,y,0]);o.rotation.x=-Math.PI/2;return o}
 function cylinder(g,n,p,r,h,m,seg=48){return mesh(g,n,new T.CylinderGeometry(r,r,h,seg),m,p)}
 function light(n,p,c,w,dist=18){const l=new T.PointLight(c,w,dist,2);l.name=n;l.position.set(...p);scene.add(l)}
 // The master envelope remains in metres, Y up. Level -4 is the public arrival.
 box('Structure','Roof',[0,-.5,0],[80,1,45],M.concrete);
 box('Structure','Foundation',[0,-21.5,0],[80,1,45],M.concrete);
 for(const side of [-1,1]){
 box('Structure','Long wall',[0,-11,side*22],[80,20,1],M.concrete);
 box('Structure','End wall',[side*39.5,-11,0],[1,20,44],M.concrete);
 for(const z of [-18,-9,0,9,18]){box('Structure','Monumental pier',[side*20,-11,z],[1.8,20,1.8],M.ceramic,.08);box('Structure','Pier bronze inlay',[side*19.06,-11,z],[.06,18,.24],M.bronze);box('Lighting','Pier vertical light',[side*19.01,-8,z],[.045,5,.12],M.gold)}
 }
 for(const y of [-4,-9,-14]){
 annulus('Circulation','Ring gallery',9.8,13.8,y-.32,.32,M.floor);
 ring('Circulation','Inner bronze handrail',9.83,y+1.08,.055,M.bronze);
 ring('Lighting','Inner luminous cornice',10.05,y-.23,.065,M.gold);
 for(let i=0;i<80;i++){let a=i*Math.PI*2/80;const p=polar(9.83,a,y+.51);cylinder('Circulation','Guard post',p,.035,1.02,M.bronze,12)}
 for(const side of [-1,1]){
 // Split the deck around stair wells, rather than burying flights in slabs.
 for(const [x,w,z,d] of [[27.7,23.4,0,42],[15.4,1.2,0,42],[17.8,3.6,6.1,29.8],[17.8,3.6,-16.2,9.6]])box('Circulation','Side deck',[side*x,y-.18,z],[w,.36,d],M.floor);
 box('Circulation','Radial bridge',[side*13.9,y-.18,0],[3,.36,4],M.floor);
 for(const z of [-2,2])box('Circulation','Bridge guard',[side*13.9,y+.54,z],[3,1.08,.06],M.glass);
 for(const z of [-16,-8,8,16]){
 box('Rooms','Room rear wall',[side*37.7,y+1.8,z],[.22,3.6,7.6],M.ceramic);
 box('Rooms','Room ceiling',[side*31.5,y+3.75,z],[12.3,.24,7.6],M.ceramic);
 for(const dz of [-3.8,3.8])box('Rooms','Room side wall',[side*31.5,y+1.8,z+dz],[12.3,3.6,.15],M.ceramic);
 // Facade has an open 2m entrance at center, glass bays either side.
 for(const dz of [-2.4,2.4]){
 box('Rooms','Observation glazing',[side*25.4,y+1.65,z+dz],[.10,3.3,2.6],M.glass);
 for(const dd of [-1.25,1.25])box('Rooms','Bronze mullion',[side*25.4,y+1.65,z+dz+dd],[.16,3.3,.10],M.bronze);
 }
 box('Lighting','Recessed room light',[side*31.5,y+3.60,z],[5,.09,.16],M.gold);light('Room warm light',[side*31.5,y+3.1,z],0xffe1b5,55,9);
 if(y===-4){
 // Public salon: built-in bench, planted trough and a shared reading table.
 box('Furniture','Walnut-tone bench base',[side*35.7,y+.27,z],[.72,.54,4.6],M.bronze,.08);
 box('Furniture','Upholstered seat',[side*35.7,y+.59,z],[.77,.16,4.6],M.red,.07);
 box('Furniture','Upholstered back',[side*36.05,y+.94,z],[.18,.65,4.6],M.red,.07);
 box('Furniture','Reading table',[side*33.8,y+.72,z],[1.25,.13,2.4],M.dark,.06);
 for(const dz of [-.8,.8])cylinder('Furniture','Table pedestal',[side*33.8,y+.34,z+dz],.12,.68,M.bronze);
 }else{
 for(const dz of [-2.3,0,2.3]){
 box('Equipment','Instrument plinth',[side*35.1,y+.75,z+dz],[1.5,1.5,1.7],M.dark,.08);
 box('Equipment','Cream enamel fascia',[side*34.31,y+1.02,z+dz],[.08,.65,1.35],M.ceramic,.025);
 box('Equipment','Status display',[side*34.25,y+1.15,z+dz],[.04,.24,.8],M.cyan,.015);
 for(let k=0;k<4;k++)box('Equipment','Analog switch',[side*34.23,y+.85,z+dz-.42+k*.28],[.09,.10,.10],k===0?M.red:M.bronze,.02);
 tube('Networks','Equipment service connection',[[side*35.8,y+.5,z+dz],[side*36.5,y+.5,z+dz],[side*37.2,y+2.9,z+dz],[side*37.2,y+3.3,z]],.055,M.steel);
 }}
 }
 // Side deck planted niches. Deterministic shapes, no random clutter.
 if(y===-4)for(const z of [-12,0,12]){
 box('Gardens','Ceramic planter',[side*22.2,y+.38,z],[1.25,.76,3.2],M.ceramic,.1);
 box('Gardens','Soil',[side*22.2,y+.77,z],[1.09,.07,3.02],M.soil);
 for(let j=0;j<9;j++){let zz=z-1.25+j*.31;for(let k=0;k<5;k++){let a=k*2.399+j;const o=mesh('Gardens','Fern frond',new T.SphereGeometry(1,10,8),k%2?M.leaf:M.leaf2,[side*22.2+.22*Math.cos(a),y+1.02+.12*(k%3),zz+.18*Math.sin(a)]);o.scale.set(.12,.48,.095);o.rotation.set(.55*Math.cos(a),a,.65*Math.sin(a))}}
 }
 }
 }
 // Mechanical core: restrained central heart, transparent containment and structural ribs.
 mesh('Core','Aeternium heart',new T.SphereGeometry(.6,64,32),M.cyan,[0,-12,0]);
 const chamber=mesh('Core','Containment glazing',new T.CylinderGeometry(6,6,14,192,1,true),M.glass,[0,-12,0]);chamber.castShadow=false;
 for(const y of [-19,-14,-9,-5])ring('Core','Containment flange',6.03,y,.23,M.bronze);
 for(let i=0;i<16;i++){const a=i*Math.PI*2/16;cylinder('Core','Glazing structural mullion',polar(6.05,a,-12),.085,14,M.steel,16)}
 for(let i=0;i<8;i++){const a=i*Math.PI/4;
 tube('Core','Internal light filament',[polar(.6,a,-12),polar(1.7,a+.3,-11),polar(3.2,a+.45,-9.6),polar(4.4,a,-7),polar(5.9,a,-5.3)],.055,M.cyan);
 tube('Networks','Return manifold',[polar(5.9,a,-18.5),polar(7.4,a,-19.7),polar(11,a,-19.7),polar(15,a,-19.7)],.32,M.steel);
 tube('Structure','Sculptural ceiling rib',[polar(6.1,a,-5),polar(7.7,a,-2.6),polar(12,a,-1.7),polar(19,a,-1.7)],.27,M.ceramic);
 tube('Lighting','Ceiling rib inlay',[polar(6.1,a,-5.22),polar(7.7,a,-2.82),polar(12,a,-1.92),polar(19,a,-1.92)],.045,M.gold);
 light('Ring illumination',polar(12,a,-2.3),0xffd5a5,180,18);
 }
 light('Core light',[0,-12,0],0x60dbff,420,22);
 // Two stair towers with step landings; clearance at sides of bridge.
 for(const side of [-1,1])for(const base of [-14,-9]){
 const x=side*17.8;for(let j=0;j<25;j++)box('Circulation','Stair tread',[x,base+.1+j*.2,-10+j*.32],[2.5,.20,.34],M.floor);
 for(const dx of [-1.2,1.2])tube('Circulation','Stair handrail',[[x+dx,base+1.1,-10],[x+dx,base+3.5,-6.16],[x+dx,base+5.9,-2.32]],.045,M.bronze);
 box('Circulation','Stair lower landing',[x,base-.12,-10.65],[2.5,.24,1.3],M.floor);
 box('Circulation','Stair upper landing',[x,base+4.88,-1.55],[2.5,.24,1.3],M.floor);
 box('Circulation','Lower landing link',[side*16.4,base-.12,-10.65],[2.8,.24,1.3],M.floor);
 box('Circulation','Upper landing link',[side*16.4,base+4.88,-1.55],[2.8,.24,1.3],M.floor);
 }
 // Vector-like mosaic: geometric Soviet sunburst in ceramic and red enamel.
 box('Art','Mosaic backing',[0,-6.8,21.42],[9,4.8,.12],M.ceramic);
 for(let j=0;j<18;j++){const a=j*Math.PI/9;const o=box('Art','Sunburst tessera',[1.5*Math.cos(a),-6.8+1.5*Math.sin(a),21.33],[1.4,.15,.045],j%3===0?M.red:M.bronze);o.rotation.z=a;}
 const disk=mesh('Art','Mosaic sun',new T.CircleGeometry(.65,64),M.red,[0,-6.8,21.30]);disk.rotation.y=Math.PI;
 // Architectural arrival promenade: axial bridge, framed portal and terrazzo inlays.
 box('Circulation','North ceremonial bridge',[0,-4.18,17.55],[5.6,.36,8.1],M.floor);
 for(const x of [-2.7,2.7]){
 box('Circulation','Ceremonial bridge parapet',[x,-3.48,17.55],[.12,1.04,8.1],M.glass);
 box('Circulation','Bronze parapet cap',[x,-2.94,17.55],[.14,.08,8.1],M.bronze);
 box('Art','Floor bronze guide',[x*.77,-3.994,17.55],[.045,.012,8.1],M.bronze);
 }
 for(const x of [-5.8,5.8]){
 box('Art','Monumental portal pier',[x,-2.3,20.8],[.9,3.4,.75],M.ceramic,.08);
 box('Lighting','Portal light',[x,-2.3,20.38],[.13,2.7,.07],M.gold);
 }
 // Complete the end galleries as inhabitable decks.
 for(const y of [-4,-9,-14])for(const side of [-1,1]){
 box('Circulation','End promenade',[0,y-.18,side*19.5],[30,.36,4],M.floor);
 box('Circulation','End promenade bridge',[0,y-.18,side*15.65],[5.6,.36,3.7],M.floor);
 for(const x of [-6.5,6.5]){
 box('Furniture','Promenade bench base',[x,y+.26,side*20.15],[3.6,.52,.76],M.bronze,.08);
 box('Furniture','Promenade bench cushion',[x,y+.57,side*20.15],[3.6,.13,.78],M.red,.05);
 box('Furniture','Promenade bench back',[x,y+.91,side*20.48],[3.6,.65,.16],M.red,.06);
 }
 }
 // Framed panels and abstract ceramic friezes in a restrained Soviet modernist language.
 for(const side of [-1,1])for(const y of [-4,-9,-14])for(const z of [-19,-13,-5,5,13,19]){
 box('Art','Ceramic wall panel',[side*38.85,y+1.9,z],[.1,3.3,3.5],M.ceramic,.04);
 for(let k=0;k<5;k++){const o=box('Art','Geometric frieze',[side*38.78,y+2.55-k*.27,z-1.1+k*.52],[.045,.20,.48],k%2?M.bronze:M.red,.01);o.rotation.x=(k-2)*.14;}
 }
 // Sign is geometry, not an image texture. No provisional logo.
 box('Art','Name panel',[0,-2.4,21.4],[10,1.1,.12],M.dark,.035);
 // Sign text from an offline polygonal stroke alphabet; no font download needed.
 const glyph={A:['01110','10001','10001','11111','10001','10001','10001'],C:['01111','10000','10000','10000','10000','10000','01111'],S:['01111','10000','10000','01110','00001','00001','11110'],E:['11111','10000','10000','11110','10000','10000','11111'],H:['10001','10001','10001','11111','10001','10001','10001'],Y:['10001','10001','01010','00100','00100','00100','00100'],D:['11110','10001','10001','10001','10001','10001','11110'],R:['11110','10001','10001','11110','10100','10010','10001'],0:['01110','10001','10011','10101','11001','10001','01110'],L:['10000','10000','10000','10000','10000','10000','11111'],P:['11110','10001','10001','11110','10000','10000','10000'],'-':['00000','00000','00000','11111','00000','00000','00000']};
 const title='CSE HYDRA-00-ALPHA',px=.068;for(let i=0;i<title.length;i++){const rows=glyph[title[i]];if(!rows)continue;for(let j=0;j<7;j++)for(let k=0;k<5;k++)if(rows[j][k]==='1')box('Art','Sign letter '+title[i],[(title.length*3-i*6-k)*px,-2.16-j*px,21.30],[px*.98,px*.98,.045],M.gold);}
 scene.add(new T.HemisphereLight(0xb9d7e5,0x453b2f,1.1));
 const camera=new T.PerspectiveCamera(67,16/9,.05,160);camera.name='Arrival';camera.position.set(0,-2.3,18.3);camera.lookAt(0,-8,0);scene.add(camera);
 return {scene,camera,groups,materials:M};
}
export async function exportGLB(scene){return new GLTFExporter().parseAsync(scene,{binary:true,onlyVisible:true})}
