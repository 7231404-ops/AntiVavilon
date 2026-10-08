import React from 'react';
import { SlideType } from '../types';

interface SlideVisualsProps {
  type: SlideType;
}

export const SlideVisuals: React.FC<SlideVisualsProps> = ({ type }) => {
  return (
    <div className="absolute inset-0 pointer-events-none overflow-hidden z-0 select-none">
      <div className="absolute inset-0 bg-[linear-gradient(to_right,#ffffff05_1px,transparent_1px),linear-gradient(to_bottom,#ffffff05_1px,transparent_1px)] bg-[size:32px_32px]" />
      <div className="absolute inset-0 bg-radial-gradient from-transparent via-black/40 to-black/90" />

      {type === 'cover' && (
        <div className="absolute -top-20 -right-20 w-96 h-96 bg-purple-600/20 rounded-full blur-[100px] animate-pulse" />
      )}
      {type === 'tech' && (
        <div className="absolute top-1/3 -left-20 w-80 h-80 bg-blue-600/15 rounded-full blur-[90px]" />
      )}
      {type === 'infra' && (
        <div className="absolute bottom-10 right-0 w-80 h-80 bg-emerald-500/15 rounded-full blur-[100px]" />
      )}
      {type === 'analysis' && (
        <div className="absolute inset-0 flex items-center justify-center opacity-10">
          <div className="w-[300px] h-[300px] border border-cyan-400 rounded-full animate-spin duration-[20s]" />
          <div className="absolute w-[200px] h-[200px] border border-dashed border-cyan-300 rounded-full" />
        </div>
      )}
      {type === 'benchmark' && (
        <div className="absolute top-1/4 -right-10 w-72 h-72 bg-amber-500/10 rounded-full blur-[80px]" />
      )}
      {type === 'architecture' && (
        <div className="absolute bottom-1/4 -left-10 w-80 h-80 bg-rose-600/15 rounded-full blur-[90px]" />
      )}
    </div>
  );
};
