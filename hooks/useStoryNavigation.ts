import { useState, useEffect, useCallback, useRef } from 'react';

interface UseStoryNavigationProps {
  totalSlides: number;
  autoPlayDuration?: number;
  isPaused?: boolean;
}

function getInitialSlideIndex(total: number): number {
  if (typeof window === 'undefined') return 0;
  const match = window.location.hash.match(/slide=(\d+)/);
  if (match) {
    const parsed = parseInt(match[1], 10) - 1; // #slide=1 maps to index 0
    if (parsed >= 0 && parsed < total) return parsed;
  }
  return 0;
}

export function useStoryNavigation({
  totalSlides,
  autoPlayDuration = 7000,
  isPaused = false
}: UseStoryNavigationProps) {
  const [currentIndex, setCurrentIndex] = useState(() => getInitialSlideIndex(totalSlides));
  const [progress, setProgress] = useState(0);
  const touchStartX = useRef<number | null>(null);
  const touchStartY = useRef<number | null>(null);

  const updateHash = useCallback((index: number) => {
    if (typeof window === 'undefined') return;
    const targetHash = `#slide=${index + 1}`;
    if (window.location.hash !== targetHash) {
      window.history.replaceState(null, '', targetHash);
    }
  }, []);

  const goToSlide = useCallback((index: number) => {
    if (index >= 0 && index < totalSlides) {
      setCurrentIndex(index);
      setProgress(0);
      updateHash(index);
    }
  }, [totalSlides, updateHash]);

  const nextSlide = useCallback(() => {
    setCurrentIndex((prev) => {
      const next = prev < totalSlides - 1 ? prev + 1 : prev;
      updateHash(next);
      return next;
    });
    setProgress(0);
  }, [totalSlides, updateHash]);

  const prevSlide = useCallback(() => {
    setCurrentIndex((prev) => {
      const next = prev > 0 ? prev - 1 : 0;
      updateHash(next);
      return next;
    });
    setProgress(0);
  }, [updateHash]);

  // Sync with browser back/forward buttons
  useEffect(() => {
    const handleHashChange = () => {
      const targetIndex = getInitialSlideIndex(totalSlides);
      setCurrentIndex(targetIndex);
      setProgress(0);
    };

    window.addEventListener('hashchange', handleHashChange);
    return () => window.removeEventListener('hashchange', handleHashChange);
  }, [totalSlides]);

  // Set initial hash if not present
  useEffect(() => {
    updateHash(currentIndex);
  }, [currentIndex, updateHash]);

  // Autoplay progression
  useEffect(() => {
    if (isPaused) return;

    const intervalStep = 50;
    const stepIncrement = (intervalStep / autoPlayDuration) * 100;

    const timer = setInterval(() => {
      setProgress((prev) => {
        if (prev >= 100) {
          if (currentIndex < totalSlides - 1) {
            nextSlide();
            return 0;
          }
          return 100;
        }
        return prev + stepIncrement;
      });
    }, intervalStep);

    return () => clearInterval(timer);
  }, [currentIndex, isPaused, autoPlayDuration, nextSlide, totalSlides]);

  // Keyboard navigation
  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
      if (e.key === 'ArrowRight' || e.key === ' ') {
        e.preventDefault();
        nextSlide();
      } else if (e.key === 'ArrowLeft') {
        e.preventDefault();
        prevSlide();
      }
    };
    window.addEventListener('keydown', handleKeyDown);
    return () => window.removeEventListener('keydown', handleKeyDown);
  }, [nextSlide, prevSlide]);

  // Touch gesture handlers
  const handleTouchStart = (e: React.TouchEvent) => {
    touchStartX.current = e.touches[0].clientX;
    touchStartY.current = e.touches[0].clientY;
  };

  const handleTouchEnd = (e: React.TouchEvent) => {
    if (touchStartX.current === null || touchStartY.current === null) return;
    const deltaX = e.changedTouches[0].clientX - touchStartX.current;
    const deltaY = e.changedTouches[0].clientY - touchStartY.current;

    if (Math.abs(deltaX) > Math.abs(deltaY) && Math.abs(deltaX) > 40) {
      if (deltaX < 0) nextSlide();
      else prevSlide();
    }
    touchStartX.current = null;
    touchStartY.current = null;
  };

  return {
    currentIndex,
    progress,
    nextSlide,
    prevSlide,
    goToSlide,
    touchHandlers: {
      onTouchStart: handleTouchStart,
      onTouchEnd: handleTouchEnd
    }
  };
}
