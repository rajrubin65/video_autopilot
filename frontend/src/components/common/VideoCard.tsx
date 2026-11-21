import React from 'react';
import { Trend } from '../../types';
import { Flame, Eye, ThumbsUp, MessageSquare, Sparkles, ExternalLink, ArrowUpRight } from 'lucide-react';
import { useNavigate } from 'react-router-dom';

interface VideoCardProps {
  trend: Trend;
  onAnalyze?: (trend: Trend) => void;
  viewMode?: 'grid' | 'list';
}

export const VideoCard: React.FC<VideoCardProps> = ({ trend, onAnalyze, viewMode = 'grid' }) => {
  const navigate = useNavigate();

  const formatNumber = (num: number) => {
    if (num >= 1000000) return `${(num / 1000000).toFixed(1)}M`;
    if (num >= 1000) return `${(num / 1000).toFixed(1)}K`;
    return num.toString();
  };

  const handleCreateScript = (e: React.MouseEvent) => {
    e.stopPropagation();
    navigate(`/scripts?trend_id=${trend.id}`);
  };

  if (viewMode === 'list') {
    return (
      <div className="yt-card p-3 flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4 group hover:bg-[#282828]/60 cursor-pointer">
        <div className="flex items-center space-x-4">
          <div className="relative w-40 aspect-video rounded-lg overflow-hidden shrink-0 bg-[#272727]">
            <img
              src={trend.thumbnail_url || 'https://images.unsplash.com/photo-1618005182384-a83a8bd57fbe?w=800'}
              alt={trend.title}
              className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-300"
            />
            <span className="absolute bottom-1 right-1 bg-black/80 font-mono text-[10px] px-1.5 py-0.5 rounded text-white font-medium">
              {trend.duration}
            </span>
          </div>

          <div className="space-y-1">
            <div className="flex items-center space-x-2">
              <span className="text-[10px] font-bold px-2 py-0.5 rounded bg-[#FF0000]/20 text-[#FF4E45] border border-[#FF0000]/30">
                {trend.trend_score.toFixed(1)} SCORE
              </span>
              <span className={`text-[10px] font-bold px-2 py-0.5 rounded border ${
                trend.format === 'Shorts'
                  ? 'bg-[#FF0000] text-white border-[#FF0000]'
                  : 'bg-[#272727] text-[#AAAAAA] border-[#3F3F3F]'
              }`}>
                {trend.format === 'Shorts' ? '⚡ SHORTS' : trend.format}
              </span>
              <span className="text-xs text-[#AAAAAA]">{trend.category}</span>
              <span className="text-xs text-[#717171]">• {trend.region}</span>
            </div>
            <h3 className="font-semibold text-sm text-white line-clamp-1 group-hover:text-[#3EA6FF] transition-colors">
              {trend.title}
            </h3>
            <p className="text-xs text-[#AAAAAA]">{trend.channel_title}</p>
            <div className="flex items-center space-x-3 text-xs text-[#AAAAAA]">
              <span>{formatNumber(trend.view_count)} views</span>
              <span>•</span>
              <span className="text-[#2BA640] font-medium flex items-center">
                <ArrowUpRight className="w-3 h-3 mr-0.5" />
                {formatNumber(trend.velocity_score)} /hr
              </span>
            </div>
          </div>
        </div>

        <div className="flex items-center space-x-2 shrink-0">
          <a
            href={trend.url}
            target="_blank"
            rel="noopener noreferrer"
            onClick={(e) => e.stopPropagation()}
            className="p-1.5 rounded-full hover:bg-[#383838] text-[#AAAAAA] hover:text-white"
            title="Watch on YouTube"
          >
            <ExternalLink className="w-4 h-4" />
          </a>
          <button
            onClick={() => onAnalyze && onAnalyze(trend)}
            className="px-3 py-1.5 rounded-full bg-[#272727] hover:bg-[#383838] border border-[#3F3F3F] text-xs font-medium text-white transition-colors"
          >
            Analyze Strategy
          </button>
          <button
            onClick={handleCreateScript}
            className="px-3.5 py-1.5 rounded-full bg-[#FF0000] hover:bg-[#CC0000] text-xs font-medium text-white shadow transition-all flex items-center space-x-1"
          >
            <Sparkles className="w-3 h-3" />
            <span>Create Script</span>
          </button>
        </div>
      </div>
    );
  }

  return (
    <div
      onClick={() => onAnalyze && onAnalyze(trend)}
      className="yt-card overflow-hidden group flex flex-col cursor-pointer hover:border-[#555555] transition-all"
    >
      {/* Thumbnail Container */}
      <div className="relative aspect-video w-full bg-[#272727] overflow-hidden">
        <img
          src={trend.thumbnail_url || 'https://images.unsplash.com/photo-1618005182384-a83a8bd57fbe?w=800'}
          alt={trend.title}
          className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-300"
        />
        {/* Duration badge bottom-right */}
        <span className="absolute bottom-2 right-2 bg-black/85 backdrop-blur-sm font-mono text-[11px] px-1.5 py-0.5 rounded text-white font-medium">
          {trend.duration}
        </span>
        {/* Trend Score Pill top-left */}
        <div className="absolute top-2 left-2 flex items-center space-x-1.5 bg-[#0F0F0F]/80 backdrop-blur-md px-2 py-0.5 rounded-full border border-[#FF0000]/40">
          <Flame className="w-3 h-3 text-[#FF0000] fill-[#FF0000]" />
          <span className="text-[11px] font-bold text-white tracking-wide">
            {trend.trend_score.toFixed(1)}
          </span>
        </div>
        {/* Format Badge top-right */}
        <span className={`absolute top-2 right-2 text-[10px] font-bold px-2 py-0.5 rounded border ${
          trend.format === 'Shorts'
            ? 'bg-[#FF0000] text-white border-[#FF0000] shadow'
            : 'bg-[#272727]/90 text-[#E0E0E0] border-[#3F3F3F]'
        }`}>
          {trend.format === 'Shorts' ? '⚡ SHORTS' : trend.format}
        </span>
      </div>

      {/* Video Metadata */}
      <div className="p-3.5 flex flex-col flex-1 justify-between space-y-3">
        <div className="space-y-1.5">
          <h3 className="font-medium text-sm text-[#F1F1F1] line-clamp-2 leading-snug group-hover:text-[#3EA6FF] transition-colors">
            {trend.title}
          </h3>
          <p className="text-xs text-[#AAAAAA] hover:text-white transition-colors">
            {trend.channel_title}
          </p>
          <div className="flex items-center space-x-2 text-xs text-[#AAAAAA]">
            <span>{formatNumber(trend.view_count)} views</span>
            <span>•</span>
            <span className="text-[#2BA640] font-medium flex items-center">
              <ArrowUpRight className="w-3 h-3 mr-0.5" />
              {formatNumber(trend.velocity_score)} /hr
            </span>
          </div>
        </div>

        {/* Action Row */}
        <div className="pt-2 border-t border-[#2F2F2F] flex items-center justify-between">
          <div className="flex items-center space-x-2 text-[11px] text-[#717171]">
            <a
              href={trend.url}
              target="_blank"
              rel="noopener noreferrer"
              onClick={(e) => e.stopPropagation()}
              className="text-[#AAAAAA] hover:text-[#FF0000] flex items-center space-x-1"
              title="Watch on YouTube"
            >
              <ExternalLink className="w-3 h-3" />
              <span>YouTube</span>
            </a>
          </div>

          <button
            onClick={handleCreateScript}
            className="px-2.5 py-1 rounded-full bg-[#FF0000]/20 hover:bg-[#FF0000] text-[#FF4E45] hover:text-white border border-[#FF0000]/30 text-xs font-medium transition-all flex items-center space-x-1"
          >
            <Sparkles className="w-3 h-3" />
            <span>Create</span>
          </button>
        </div>
      </div>
    </div>
  );
};
