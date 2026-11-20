import React, { useState, useEffect } from 'react';
import { api } from '../../services/api';
import { CalendarClock, Play, Clock, ShieldCheck, Plus, CheckCircle2 } from 'lucide-react';

export const SchedulerPage: React.FC = () => {
  const [schedules, setSchedules] = useState<any[]>([]);
  const [rules, setRules] = useState<any[]>([]);

  useEffect(() => {
    api.getSchedules().then(setSchedules).catch(console.error);
    api.getRules().then(setRules).catch(console.error);
  }, []);

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold tracking-tight text-white">Scheduler & Automation Engine</h1>
        <p className="text-xs text-[#AAAAAA] mt-1">
          Configure background APScheduler cron tasks, virality trigger rules, and autonomous content research pipelines.
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Scheduled Tasks */}
        <div className="bg-[#1F1F1F] border border-[#333333] rounded-2xl p-5 space-y-4">
          <div className="flex items-center space-x-2 border-b border-[#2D2D2D] pb-3">
            <CalendarClock className="w-4 h-4 text-[#FF0000]" />
            <h3 className="font-bold text-xs uppercase tracking-wider text-white">Recurring Schedules (APScheduler)</h3>
          </div>

          <div className="space-y-3">
            {schedules.map((sc) => (
              <div key={sc.id} className="bg-[#242424] p-3.5 rounded-xl border border-[#383838] flex items-center justify-between">
                <div className="space-y-1">
                  <div className="flex items-center space-x-2">
                    <h4 className="font-bold text-xs text-white">{sc.name}</h4>
                    <span className="text-[9px] font-bold px-1.5 py-0.2 rounded bg-[#2BA640]/20 text-[#2BA640]">ACTIVE</span>
                  </div>
                  <p className="text-[11px] text-[#AAAAAA]">Cron: {sc.cron_expression || `Every ${sc.interval_minutes}m`}</p>
                </div>
                <button className="yt-btn-secondary text-[11px] py-1 px-3">Run Now</button>
              </div>
            ))}
          </div>
        </div>

        {/* Automation Event Rules */}
        <div className="bg-[#1F1F1F] border border-[#333333] rounded-2xl p-5 space-y-4">
          <div className="flex items-center space-x-2 border-b border-[#2D2D2D] pb-3">
            <ShieldCheck className="w-4 h-4 text-[#3EA6FF]" />
            <h3 className="font-bold text-xs uppercase tracking-wider text-white">Event Rules (IF-THEN)</h3>
          </div>

          <div className="space-y-3">
            {rules.map((r) => (
              <div key={r.id} className="bg-[#242424] p-3.5 rounded-xl border border-[#383838] space-y-1.5">
                <div className="flex items-center justify-between">
                  <h4 className="font-bold text-xs text-white">{r.name}</h4>
                  <span className="text-[9px] font-bold px-1.5 py-0.2 rounded bg-[#3EA6FF]/20 text-[#3EA6FF]">ENABLED</span>
                </div>
                <p className="text-[11px] text-[#AAAAAA]">
                  IF <span className="text-white font-mono">{r.trigger_event}</span> THEN notify creator & generate draft.
                </p>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
};
