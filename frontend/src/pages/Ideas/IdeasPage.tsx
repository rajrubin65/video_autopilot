import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { api } from '../../services/api';
import { Lightbulb, Sparkles, Plus, ArrowRight, RefreshCw, Flame } from 'lucide-react';

export const IdeasPage: React.FC = () => {
  const navigate = useNavigate();
  const [ideas, setIdeas] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [generating, setGenerating] = useState(false);

  const fetchIdeas = async () => {
    setLoading(true);
    try {
      const data = await api.getIdeas();
      setIdeas(data);
    } catch (e) {
      console.error(e);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchIdeas();
  }, []);

  const handleGenerateFromLiveTrends = async () => {
    setGenerating(true);
    try {
      const created = await api.generateIdeasFromTrends();
      setIdeas((prev) => [...created, ...prev]);
    } catch (e) {
      console.error(e);
    } finally {
      setGenerating(false);
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-white">Content Ideas & Concepts</h1>
          <p className="text-xs text-[#AAAAAA] mt-1">
            Real original viral concepts derived directly from live trending YouTube topics.
          </p>
        </div>

        <div className="flex items-center space-x-2">
          <button
            onClick={handleGenerateFromLiveTrends}
            disabled={generating}
            className="yt-btn-primary text-xs flex items-center space-x-1.5 shadow"
          >
            <Flame className={`w-3.5 h-3.5 ${generating ? 'animate-spin' : ''}`} />
            <span>{generating ? 'Deriving From Live Trends...' : 'Generate from Live Trends'}</span>
          </button>
        </div>
      </div>

      {loading ? (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
          {[1, 2, 3].map((n) => (
            <div key={n} className="yt-card h-48 animate-pulse bg-[#1F1F1F] rounded-xl" />
          ))}
        </div>
      ) : ideas.length === 0 ? (
        <div className="yt-card p-12 text-center space-y-3 rounded-2xl">
          <Lightbulb className="w-12 h-12 text-[#FF0000] mx-auto opacity-50" />
          <h3 className="font-bold text-sm text-white">No Ideas Saved Yet</h3>
          <p className="text-xs text-[#AAAAAA] max-w-sm mx-auto">
            Click "Generate from Live Trends" above to automatically derive original content angles from current viral YouTube videos.
          </p>
          <button
            onClick={handleGenerateFromLiveTrends}
            disabled={generating}
            className="yt-btn-primary text-xs"
          >
            Generate from Live Trends
          </button>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
          {ideas.map((idea) => (
            <div
              key={idea.id}
              className="yt-card p-5 space-y-4 flex flex-col justify-between hover:border-[#555555] transition-all"
            >
              <div className="space-y-3">
                <div className="flex items-center justify-between">
                  <span className="text-[10px] font-bold px-2 py-0.5 rounded bg-[#FF0000]/20 text-[#FF4E45] border border-[#FF0000]/30">
                    {idea.estimated_virality_score || 90.0} VIRALITY INDEX
                  </span>
                  <span className="text-[11px] text-[#AAAAAA]">{idea.format || 'Long-form'}</span>
                </div>

                <h3 className="font-bold text-sm text-white leading-snug">{idea.title}</h3>
                {idea.hook && (
                  <p className="text-xs text-[#D0D0D0] leading-relaxed italic bg-[#151515] p-3 rounded-lg border border-[#2A2A2A]">
                    "{idea.hook}"
                  </p>
                )}

                <div className="flex flex-wrap gap-1.5">
                  {idea.tags?.map((tag: string, idx: number) => (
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
      )}
    </div>
  );
};
