import React from 'react';

interface ProgressBarProps {
  total: number;
  activeIndex: number;
  currentProgress: number;
  onSelect: (index: number) => void;
}

export const ProgressBar: React.FC<ProgressBarProps> = ({
  total,
  activeIndex,
  currentProgress,
  onSelect
}) => {
  return (
    <div className="absolute top-3 left-0 right-0 z-30 px-3 flex gap-1.5 h-1">
      {Array.from({ length: total }).map((_, idx) => {
        let width = '0%';
        if (idx < activeIndex) width = '100%';
        else if (idx === activeIndex) width = `${currentProgress}%`;

        return (
          <div
            key={idx}
            onClick={(e) => {
              e.stopPropagation();
              onSelect(idx);
            }}
            className="flex-1 bg-white/20 rounded-full h-full overflow-hidden cursor-pointer backdrop-blur-sm"
          >
            <div
              className="bg-white h-full transition-[width] duration-75 ease-linear"
              style={{ width }}
            />
          </div>
        );
      })}
    </div>
  );
};
