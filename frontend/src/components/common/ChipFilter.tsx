import React from 'react';

interface ChipFilterProps {
  options: string[];
  selected: string;
  onSelect: (option: string) => void;
}

export const ChipFilter: React.FC<ChipFilterProps> = ({ options, selected, onSelect }) => {
  return (
    <div className="flex items-center space-x-2 overflow-x-auto pb-2 scrollbar-none select-none">
      {options.map((option) => {
        const isSelected = selected === option;
        return (
          <button
            key={option}
            onClick={() => onSelect(option)}
            className={`px-3.5 py-1.5 rounded-lg text-xs font-medium whitespace-nowrap transition-all duration-150 ${
              isSelected
                ? 'bg-white text-black font-semibold shadow'
                : 'bg-[#272727] text-[#F1F1F1] hover:bg-[#383838] border border-transparent'
            }`}
          >
            {option}
          </button>
        );
      })}
    </div>
  );
};
