import React from 'react';
import { Settings, Database, HardDrive, CheckCircle2, ShieldCheck, Cpu } from 'lucide-react';

export const SettingsPage: React.FC = () => {
  return (
    <div className="space-y-6 max-w-4xl">
      <div>
        <h1 className="text-2xl font-bold tracking-tight text-white">Studio System Settings</h1>
        <p className="text-xs text-[#AAAAAA] mt-1">
          Inspect database health, SQLite WAL mode status, media storage paths, and external API configurations.
        </p>
      </div>

      <div className="bg-[#1F1F1F] border border-[#333333] rounded-2xl p-6 space-y-6">
        <div className="flex items-center space-x-2 border-b border-[#2D2D2D] pb-3">
          <Database className="w-4 h-4 text-[#FF0000]" />
          <h3 className="font-bold text-xs uppercase tracking-wider text-white">Storage & Engine Architecture</h3>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 text-xs">
          <div className="bg-[#242424] p-4 rounded-xl border border-[#383838] space-y-1">
            <span className="text-[10px] uppercase font-bold text-[#AAAAAA]">Database Engine</span>
            <h4 className="text-sm font-bold text-white flex items-center space-x-1.5">
              <span>SQLite 3 (WAL Mode Active)</span>
              <CheckCircle2 className="w-3.5 h-3.5 text-[#2BA640]" />
            </h4>
            <p className="text-[11px] text-[#AAAAAA]">Foreign key enforcement enabled. Ready for PostgreSQL migration.</p>
          </div>

          <div className="bg-[#242424] p-4 rounded-xl border border-[#383838] space-y-1">
            <span className="text-[10px] uppercase font-bold text-[#AAAAAA]">Video Render Engine</span>
            <h4 className="text-sm font-bold text-white flex items-center space-x-1.5">
              <span>FFmpeg 9.0 Essentials</span>
              <CheckCircle2 className="w-3.5 h-3.5 text-[#2BA640]" />
            </h4>
            <p className="text-[11px] text-[#AAAAAA]">Hardware-accelerated H.264 & AAC stereo composition pipeline.</p>
          </div>
        </div>

        <div className="space-y-3 pt-2">
          <h4 className="font-bold text-xs uppercase tracking-wider text-white">Media Directory Paths</h4>
          <div className="space-y-2 text-xs font-mono">
            <div className="bg-[#151515] p-3 rounded-xl border border-[#2B2B2B] flex justify-between">
              <span className="text-[#AAAAAA]">Storage Root:</span>
              <span className="text-white">./storage</span>
            </div>
            <div className="bg-[#151515] p-3 rounded-xl border border-[#2B2B2B] flex justify-between">
              <span className="text-[#AAAAAA]">Rendered Exports:</span>
              <span className="text-white">./storage/exports</span>
            </div>
            <div className="bg-[#151515] p-3 rounded-xl border border-[#2B2B2B] flex justify-between">
              <span className="text-[#AAAAAA]">Scene Media:</span>
              <span className="text-white">./storage/media</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};
