import React from 'react';
import {AbsoluteFill} from 'remotion';
import type {Shot,Cue} from './index';
export type Props={shot:Shot;frame:number;local:number;current:Cue;cues:Cue[]};
export const Artwork=({shot}:Props)=><AbsoluteFill>
 <div style={{position:'absolute',top:155,left:36,right:36,color:'#64f4c4',fontSize:62}}>{shot.title}</div>
</AbsoluteFill>;
