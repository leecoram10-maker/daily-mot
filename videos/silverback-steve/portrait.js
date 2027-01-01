// One picture of the 3D Steve: front, with a small view of his back.
import * as T from 'three';import {Steve} from './steve3d.js';
const W=1080,H=1350,r=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});r.setPixelRatio(window.DPR||1);r.setSize(W,H);r.shadowMap.enabled=true;r.shadowMap.type=T.PCFSoftShadowMap;document.body.append(r.domElement);
const sc=new T.Scene(),bg=new T.Color('#2f80e2');sc.background=bg;
const fl=new T.Mesh(new T.CircleGeometry(30,40),new T.ShadowMaterial({opacity:.3}));fl.rotation.x=-Math.PI/2;fl.receiveShadow=true;sc.add(fl);
sc.add(new T.HemisphereLight('#ffffff','#7b7f8c',2.0));const sun=new T.DirectionalLight('#fff1dc',2.6);sun.position.set(2.2,5.2,5);sun.castShadow=true;sun.shadow.mapSize.set(4096,4096);sun.shadow.bias=-.0005;sun.shadow.normalBias=.015;sun.shadow.radius=3;Object.assign(sun.shadow.camera,{left:-3,right:3,top:3,bottom:-3,near:.5,far:20});sc.add(sun);
const rim=new T.DirectionalLight('#cfe3ff',1.3);rim.position.set(-4,3,-4);sc.add(rim);
const S=new Steve(sc,window.LOOK||{}),cam=new T.PerspectiveCamera(24,W/H,.1,60);
window.shoot=(o={})=>{S.set({...(o.pose||{})});cam.fov=o.fov||24;cam.position.set(...(o.cam||[.0,1.35,6]));cam.lookAt(...(o.at||[0,1.03,0]));cam.updateProjectionMatrix();r.render(sc,cam);return r.domElement.toDataURL('image/png')};window.ready=1;
