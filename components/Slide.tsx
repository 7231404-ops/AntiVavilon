import React from 'react';
import { SlideVisuals } from './SlideVisuals';

export interface A18SlideProps {
  slide: {
    id: number;
    type: 'cover' | 'tech' | 'infra' | 'analysis' | 'benchmark' | 'architecture';
    tag: string;
    title: string;
    subtitle?: string;
    lead?: string;
    metrics?: Array<{ label: string; value: string; verified?: boolean }>;
    chips?: string[];
  };
  isActive: boolean;
  onOpenEvidence: () => void;
}

export const Slide: React.FC<A18SlideProps> = ({ slide, isActive, onOpenEvidence }) => {
  if (!isActive) return null;

  return (
    <div className="relative w-full h-full flex flex-col justify-between p-6 sm:p-8 select-none">
      <SlideVisuals type={slide.type} />

      <div className="relative z-10 pt-4 flex items-center justify-between">
        <span className="inline-block text-[11px] font-mono tracking-widest uppercase px-2.5 py-1 rounded bg-white/10 text-white/90 border border-white/10 backdrop-blur-md">
          {slide.tag}
        </span>
        <button
          onClick={(e) => {
            e.stopPropagation();
            onOpenEvidence();
          }}
          className="text-[10px] font-mono px-2 py-0.5 rounded-full bg-amber-500/10 text-amber-300 border border-amber-500/30 hover:bg-amber-500/20 transition-all flex items-center gap-1 cursor-pointer active:scale-95"
        >
          <span className="w-1.5 h-1.5 rounded-full bg-amber-400 animate-pulse" />
          EVIDENCE
        </button>
      </div>

      <div className="relative z-10 my-auto flex flex-col gap-4">
        <h2 className="text-2xl sm:text-3xl font-extrabold tracking-tight text-white leading-tight">
          {slide.title}
        </h2>
        {slide.subtitle && (
          <p className="text-lg text-white/90 font-medium leading-snug">
            {slide.subtitle}
          </p>
        )}
        {slide.lead && (
          <p className="text-sm sm:text-base text-zinc-300 leading-relaxed font-normal">
            {slide.lead}
          </p>
        )}

        {slide.metrics && (
          <div className="grid grid-cols-2 gap-2 pt-2">
            {slide.metrics.map((m, idx) => (
              <div key={idx} className="p-2.5 rounded-lg bg-white/5 border border-white/10 backdrop-blur-sm relative">
                <div className="text-[10px] uppercase font-mono text-zinc-400 flex items-center justify-between">
                  <span>{m.label}</span>
                  <span className="text-[9px] text-amber-400/80">unverified</span>
                </div>
                <div className="text-sm font-semibold text-white mt-0.5">{m.value}</div>
              </div>
            ))}
          </div>
        )}

        {slide.chips && (
          <div className="flex flex-wrap gap-1.5 pt-2">
            {slide.chips.map((chip, idx) => (
              <span key={idx} className="text-xs font-mono px-2 py-0.5 rounded-md bg-white/5 text-zinc-300 border border-white/5">
                #{chip}
              </span>
            ))}
          </div>
        )}
      </div>

      <div className="relative z-10 flex items-center justify-between text-[11px] font-mono text-zinc-400 border-t border-white/10 pt-3">
        <span>A18.OS CAROUSEL ENGINE</span>
        <span>ID: 0{slide.id} / 06</span>
      </div>
    </div>
  );
};
