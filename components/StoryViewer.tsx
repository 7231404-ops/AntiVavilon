import React, { useState } from 'react';
import { useStoryNavigation } from '../hooks/useStoryNavigation';
import { ProgressBar } from './ProgressBar';
import { Slide } from './Slide';
import { CopyButton } from './CopyButton';
import { EvidenceDrawer } from './EvidenceDrawer';
import manifestData from '../story_manifest.json';

const MANIFEST_SHA256 = "8efab7396af708a50c503b45bbfcba2619d72d2c6a6c9398da0de93c8aeaed8e";

export const StoryViewer: React.FC = () => {
  const [isPaused, setIsPaused] = useState(false);
  const [isEvidenceOpen, setIsEvidenceOpen] = useState(false);

  const slides = manifestData.slides as any[];

  const {
    currentIndex,
    progress,
    nextSlide,
    prevSlide,
    goToSlide,
    touchHandlers
  } = useStoryNavigation({
    totalSlides: slides.length,
    autoPlayDuration: 7000,
    isPaused: isPaused || isEvidenceOpen
  });

  const currentSlide = slides[currentIndex];
  const currentSlideText = `[${currentSlide?.tag || ''}] ${currentSlide?.title || ''}\n\n${currentSlide?.lead || ''}`;

  if (!slides || slides.length === 0) {
    return (
      <div className="w-full max-w-[420px] h-[780px] bg-zinc-950 rounded-2xl border border-zinc-800 flex items-center justify-center text-zinc-500 font-mono text-sm">
        NO_SLIDES_LOADED
      </div>
    );
  }

  return (
    <div
      className="relative w-full max-w-[420px] h-[780px] bg-zinc-950 rounded-2xl overflow-hidden shadow-2xl border border-zinc-800 flex flex-col justify-between"
      onMouseDown={() => setIsPaused(true)}
      onMouseUp={() => setIsPaused(false)}
      onMouseLeave={() => setIsPaused(false)}
      onTouchStart={(e) => {
        setIsPaused(true);
        touchHandlers.onTouchStart(e);
      }}
      onTouchEnd={(e) => {
        setIsPaused(false);
        touchHandlers.onTouchEnd(e);
      }}
    >
      <ProgressBar
        total={slides.length}
        activeIndex={currentIndex}
        currentProgress={progress}
        onSelect={goToSlide}
      />

      <div className="absolute top-6 right-4 z-40">
        <CopyButton content={currentSlideText} />
      </div>

      {/* Зоны тапа */}
      <div className="absolute inset-0 z-20 flex">
        <div
          className="w-[30%] h-full cursor-pointer"
          onClick={(e) => {
            e.stopPropagation();
            prevSlide();
          }}
        />
        <div
          className="w-[70%] h-full cursor-pointer"
          onClick={(e) => {
            e.stopPropagation();
            nextSlide();
          }}
        />
      </div>

      <Slide
        slide={currentSlide}
        isActive={true}
        onOpenEvidence={() => setIsEvidenceOpen(true)}
      />

      <EvidenceDrawer
        isOpen={isEvidenceOpen}
        onClose={() => setIsEvidenceOpen(false)}
        slideTitle={currentSlide.title}
        claims={currentSlide.claims || []}
        manifestHash={MANIFEST_SHA256}
      />
    </div>
  );
};
