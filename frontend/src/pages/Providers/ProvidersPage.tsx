import React, { useState, useEffect } from 'react';
import { api } from '../../services/api';
import { ProviderHealth } from '../../types';
import { Cpu, CheckCircle2, AlertTriangle, XCircle, RefreshCw, ShieldCheck } from 'lucide-react';

export const ProvidersPage: React.FC = () => {
  const [healthMap, setHealthMap] = useState<Record<string, ProviderHealth>>({});
  const [loading, setLoading] = useState(true);
  const [testingKey, setTestingKey] = useState<string | null>(null);

  const fetchHealth = async () => {
    setLoading(true);
    try {
      const data = await api.getProvidersHealth();
      setHealthMap(data);
    } catch (e) {
      console.error(e);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchHealth();
  }, []);

  const handleTest = async (key: string) => {
    setTestingKey(key);
    try {
      await api.testProviderConnectivity(key);
      await fetchHealth();
    } catch (e) {
      console.error(e);
    } finally {
      setTestingKey(null);
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-white">AI Provider Gateway</h1>
          <p className="text-xs text-[#AAAAAA] mt-1">
            Modular multi-model routing, fallback handling, Antigravity CLI adapter, and offline development engines.
          </p>
        </div>

        <button
          onClick={fetchHealth}
          className="yt-btn-secondary text-xs flex items-center space-x-1.5"
        >
          <RefreshCw className="w-3.5 h-3.5" />
          <span>Refresh Status</span>
        </button>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
        {Object.entries(healthMap).map(([key, provider]) => (
          <div
            key={key}
            className="yt-card p-5 space-y-4 hover:border-[#4F4F4F] transition-all flex flex-col justify-between"
          >
            <div className="space-y-3">
              <div className="flex items-center justify-between">
                <div className="flex items-center space-x-2">
                  <Cpu className="w-4 h-4 text-[#FF0000]" />
                  <h3 className="font-bold text-sm text-white">{provider.provider_name}</h3>
                </div>
                <span className={`text-[10px] font-bold px-2 py-0.5 rounded flex items-center space-x-1 ${
                  provider.status === 'HEALTHY'
                    ? 'bg-[#2BA640]/20 text-[#2BA640] border border-[#2BA640]/30'
                    : 'bg-yellow-500/20 text-yellow-400 border border-yellow-500/30'
                }`}>
                  <CheckCircle2 className="w-3 h-3" />
                  <span>{provider.status}</span>
                </span>
              </div>

              <p className="text-xs text-[#AAAAAA]">{provider.message}</p>

              <div className="flex items-center space-x-4 text-xs font-mono text-[#717171]">
                <span>Latency: {provider.latency_ms}ms</span>
                <span>•</span>
                <span>Key: {key}</span>
              </div>

              <div className="flex flex-wrap gap-1.5 pt-1">
                {provider.capabilities?.map((cap, idx) => (
                  <span key={idx} className="text-[10px] bg-[#272727] text-[#AAAAAA] px-2 py-0.5 rounded">
                    {cap}
                  </span>
                ))}
              </div>
            </div>

            <button
              onClick={() => handleTest(key.replace(/^(llm_|image_|video_|audio_)/, ''))}
              disabled={testingKey === key}
              className="w-full yt-btn-secondary text-xs flex items-center justify-center space-x-1.5 py-2"
            >
              {testingKey === key ? (
                <>
                  <div className="w-3 h-3 border-2 border-white border-t-transparent rounded-full animate-spin" />
                  <span>Testing Connection...</span>
                </>
              ) : (
                <span>Test Live Connectivity</span>
              )}
            </button>
          </div>
        ))}
      </div>
    </div>
  );
};
