import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Lightbulb, Sparkles, Plus, ArrowRight, Bookmark } from 'lucide-react';

export const IdeasPage: React.FC = () => {
  const navigate = useNavigate();

  const [ideas] = useState([
    {
      id: '1',
      title: 'Why 90% of Autonomous AI Agents Fail in Production',
      hook: 'Most developers build agents as fragile while-loops. Here is the swarm architecture that actually runs reliably.',
      niche: 'AI Architecture',
      format: 'Long-form (16:9)',
      score: 96.4,
      tags: ['Swarm Intelligence', 'FastAPI', 'Production Engineering'],
    },
    {
      id: '2',
      title: 'I Automated My Entire YouTube Channel in 24 Hours',
      hook: 'Zero manual editing. Zero manual script writing. Here is the exact codebase behind an autonomous creator pipeline.',
      niche: 'Creator Engineering',
      format: 'Shorts (9:16)',
      score: 94.1,
      tags: ['FFmpeg', 'AI Video', 'Content Automation'],
    },
    {
      id: '3',
      title: 'Quantum Computing Reaches Practical Supremacy in 2026',
      hook: 'Silicon reached its physical limits. What researchers just pulled off changes every encryption algorithm on Earth.',
      niche: 'Deep Tech',
      format: 'Long-form (16:9)',
      score: 89.8,
      tags: ['Quantum', 'Physics', 'Future Tech'],
    },
  ]);

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-white">Content Ideas & Concepts</h1>
          <p className="text-xs text-[#AAAAAA] mt-1">
            Curated viral angles and psychological thesis statements extracted from trend intelligence.
          </p>
        </div>

        <button
          onClick={() => navigate('/scripts')}
          className="yt-btn-primary text-xs flex items-center space-x-1.5"
        >
          <Plus className="w-3.5 h-3.5" />
          <span>New Content Idea</span>
        </button>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
        {ideas.map((idea) => (
          <div
            key={idea.id}
            className="yt-card p-5 space-y-4 flex flex-col justify-between hover:border-[#555555] transition-all"
          >
            <div className="space-y-3">
              <div className="flex items-center justify-between">
                <span className="text-[10px] font-bold px-2 py-0.5 rounded bg-[#FF0000]/20 text-[#FF4E45] border border-[#FF0000]/30">
                  {idea.score} VIRALITY INDEX
                </span>
                <span className="text-[11px] text-[#AAAAAA]">{idea.format}</span>
              </div>

              <h3 className="font-bold text-sm text-white leading-snug">{idea.title}</h3>
              <p className="text-xs text-[#D0D0D0] leading-relaxed italic bg-[#151515] p-3 rounded-lg border border-[#2A2A2A]">
                "{idea.hook}"
              </p>

              <div className="flex flex-wrap gap-1.5">
                {idea.tags.map((tag, idx) => (
                  <span key={idx} className="text-[10px] bg-[#272727] text-[#AAAAAA] px-2 py-0.5 rounded-md">
                    #{tag}
                  </span>
                ))}
              </div>
            </div>

            <button
              onClick={() => navigate(`/scripts?topic=${encodeURIComponent(idea.title)}`)}
              className="w-full yt-btn-secondary text-xs flex items-center justify-center space-x-1.5 py-2 hover:bg-[#FF0000] hover:text-white hover:border-[#FF0000] transition-all"
            >
              <Sparkles className="w-3.5 h-3.5" />
              <span>Turn into Script Blueprint</span>
              <ArrowRight className="w-3 h-3" />
            </button>
          </div>
        ))}
      </div>
    </div>
  );
};
