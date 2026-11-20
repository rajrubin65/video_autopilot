import React, { useState, useEffect } from 'react';
import { api } from '../../services/api';
import { Send, CheckCircle2, Clock, AlertTriangle, ShieldCheck } from 'lucide-react';

export const PublishingPage: React.FC = () => {
  const [jobs, setJobs] = useState<any[]>([]);

  useEffect(() => {
    api.getPublishingJobs().then(setJobs).catch(console.error);
  }, []);

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-white">Publishing Manager</h1>
          <p className="text-xs text-[#AAAAAA] mt-1">
            Human-in-the-loop content publishing, video release schedules, and OAuth API connections.
          </p>
        </div>

        <div className="flex items-center space-x-1.5 px-3 py-1 bg-[#2BA640]/15 text-[#2BA640] rounded-full border border-[#2BA640]/30 text-xs font-semibold">
          <ShieldCheck className="w-3.5 h-3.5" />
          <span>Approval Gate Active</span>
        </div>
      </div>

      <div className="bg-[#1F1F1F] border border-[#333333] rounded-2xl p-6 space-y-4">
        <div className="flex items-center justify-between border-b border-[#2D2D2D] pb-3">
          <h3 className="font-bold text-xs uppercase tracking-wider text-white">Release Pipeline</h3>
          <span className="text-xs text-[#AAAAAA]">{jobs.length} Videos Queued</span>
        </div>

        {jobs.length === 0 ? (
          <div className="text-center py-12 text-xs text-[#AAAAAA] space-y-2">
            <Send className="w-10 h-10 text-[#AAAAAA] mx-auto opacity-40 mb-2" />
            <p className="text-white font-medium">No videos currently waiting in publishing queue.</p>
            <p>Direct and render a video in the Video Lab, then submit it for human approval here.</p>
          </div>
        ) : (
          <div className="space-y-3">
            {jobs.map((job) => (
              <div key={job.id} className="bg-[#242424] p-4 rounded-xl border border-[#383838] flex items-center justify-between">
                <div>
                  <h4 className="font-bold text-xs text-white">{job.metadata_json?.title || 'Video Release'}</h4>
                  <p className="text-[11px] text-[#AAAAAA]">{job.platform} • Privacy: {job.metadata_json?.privacyStatus || 'Private'}</p>
                </div>
                <div className="flex items-center space-x-2">
                  <span className="text-[10px] font-bold px-2 py-0.5 rounded bg-yellow-500/20 text-yellow-400">
                    {job.status}
                  </span>
                  <button className="yt-btn-primary text-xs">Approve & Publish</button>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};
