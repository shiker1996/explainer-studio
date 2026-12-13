import React from 'react';
import {AbsoluteFill, Audio, Composition, Img, registerRoot, staticFile, useCurrentFrame} from 'remotion';
import cfg from '../studio.json';
import data from './timeline.json';
import plan from './plan.json';
import {Artwork} from './Artwork';

export type Cue={id:string;from:number;to:number;text:string;chapter:string};
export type Shot={id:string;title:string;first:string;last:string;blender:boolean;actions:Record<string,string>;look?:string};
const cues:Cue[]=data.cues;
const shots:Shot[]=plan;
const end=data.frames;
const label:React.CSSProperties={fontFamily:'Microsoft YaHei, PingFang SC, Noto Sans CJK SC, sans-serif',color:'#f4f8fc',fontWeight:700,textAlign:'center'};
const Outro=()=> <AbsoluteFill style={{...label,background:'#091524',alignItems:'center',justifyContent:'center',gap:35}}>
 {cfg.avatar&&<Img src={staticFile('brand.jpg')} style={{width:220,height:220,borderRadius:'50%',border:'5px solid #64f4c4'}}/>}
 <div style={{fontSize:62}}>{cfg.brand}</div>
 <div style={{fontSize:34,padding:'20px 44px',background:'#64f4c4',color:'#091524',borderRadius:60}}>＋ 关注{cfg.brand}</div>
</AbsoluteFill>;
const Film=()=>{
 const frame=useCurrentFrame()+1;
 if(frame>end)return <Outro/>;
 const current=cues.filter(c=>c.from<=frame).at(-1)!;
 const shot=shots.find(s=>cues.find(c=>c.id===s.first)!.from<=frame && cues.find(c=>c.id===s.last)!.from>=current.from)!;
 const start=cues.find(c=>c.id===shot.first)!.from;
 const local=frame-start;
 return <AbsoluteFill style={{...label,background:'radial-gradient(ellipse at 50% 46%,#153950,#091524 68%)'}}>
  <Audio src={staticFile('voice.wav')}/>
  {cfg.sfx&&<Audio src={staticFile('sfx.wav')}/>}
  <div style={{display:'flex',justifyContent:'space-between',padding:'60px 48px',fontSize:23,color:'#a5bdd0'}}><span>{cfg.brand}　/　{cfg.series}</span><span style={{color:'#64f4c4'}}>{current.chapter}</span></div>
  {shot.blender&&<Img src={staticFile('layers/'+shot.id+'/r'+String(local+1).padStart(4,'0')+'.png')} style={{position:'absolute',inset:0,width:'100%',height:'100%'}}/>}
  <Artwork {...{shot,frame,local,current,cues}}/>
  <div style={{position:'absolute',top:1090,left:28,right:28,lineHeight:1.35,fontSize:36}}>{frame<=current.to?current.text:''}</div>
  <div style={{position:'absolute',left:50,right:50,bottom:53,height:6,background:'#243d51'}}><div style={{height:6,width:(100*frame/end)+'%',background:'#64f4c4'}}/></div>
 </AbsoluteFill>;
};
const Root=()=> <>
 {end>0&&<Composition id="Film" component={Film} width={720} height={1280} fps={30} durationInFrames={end+90}/>}
 <Composition id="Outro" component={Outro} width={720} height={1280} fps={30} durationInFrames={90}/>
</>;
registerRoot(Root);
