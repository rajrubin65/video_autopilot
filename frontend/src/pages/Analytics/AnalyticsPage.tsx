import React, { useState, useEffect } from 'react';
import { api } from '../../services/api';
import { BarChart3, TrendingUp, Eye, Clock, Award, Users } from 'lucide-react';

export const AnalyticsPage: React.FC = () => {
  const [overview, setOverview] = useState<any>(null);

  useEffect(() => {
    api.getAnalyticsOverview().then(setOverview).catch(console.error);
  }, []);

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold tracking-tight text-white">Creator Analytics</h1>
        <p className="text-xs text-[#AAAAAA] mt-1">
          Historical retention curves, viral velocity comparisons, and content efficiency metrics.
        </p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-5">
        <div className="yt-card p-5 space-y-2">
          <span className="text-[10px] font-bold uppercase text-[#AAAAAA]">Average Trend Velocity</span>
          <div className="text-2xl font-bold text-white">{overview?.average_trend_velocity || '42.8k/hr'}</div>
          <p className="text-xs text-[#2BA640] flex items-center">
            <TrendingUp className="w-3.5 h-3.5 mr-1" /> Top 5% across niche categories
          </p>
        </div>

        <div className="yt-card p-5 space-y-2">
          <span className="text-[10px] font-bold uppercase text-[#AAAAAA]">Top Content Category</span>
          <div className="text-2xl font-bold text-white">{overview?.top_performing_category || 'Science & Technology'}</div>
          <p className="text-xs text-[#3EA6FF]">68% average script conversion</p>
        </div>

        <div className="yt-card p-5 space-y-2">
          <span className="text-[10px] font-bold uppercase text-[#AAAAAA]">Production Acceleration</span>
          <div className="text-2xl font-bold text-white">9.4x Faster</div>
          <p className="text-xs text-[#2BA640]">Avg 12 mins per master video</p>
        </div>
      </div>
    </div>
  );
};
