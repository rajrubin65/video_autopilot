import React, { useState, useEffect } from 'react';
import { api } from '../../services/api';
import { BookOpen, Copy, Plus } from 'lucide-react';

export const PromptsPage: React.FC = () => {
  const [prompts, setPrompts] = useState<any[]>([]);

  useEffect(() => {
    api.getPrompts().then(setPrompts).catch(console.error);
  }, []);

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-white">Prompt Template Library</h1>
          <p className="text-xs text-[#AAAAAA] mt-1">
            Structured system prompts for trend deconstruction, 3-act narrative scripting, and cinematic scene prompts.
          </p>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
        {prompts.map((p) => (
          <div key={p.id} className="yt-card p-5 space-y-3 flex flex-col justify-between">
            <div className="space-y-2">
              <span className="text-[10px] uppercase font-bold text-[#FF4E45]">{p.category}</span>
              <h4 className="font-bold text-sm text-white">{p.name}</h4>
              <p className="text-xs text-[#AAAAAA] font-mono leading-relaxed bg-[#151515] p-3 rounded-lg border border-[#2B2B2B]">
                {p.template}
              </p>
            </div>

            <div className="flex items-center justify-between text-xs text-[#717171] pt-2">
              <span>Variables: {p.variables?.join(', ')}</span>
              <button className="text-xs text-[#3EA6FF] hover:underline flex items-center space-x-1">
                <Copy className="w-3 h-3" />
                <span>Copy</span>
              </button>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};
