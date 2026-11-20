import React, { useState, useEffect } from 'react';
import { api } from '../../services/api';
import { Users, Volume2, Plus, Sparkles, Image, Check } from 'lucide-react';

export const AssetsPage: React.FC = () => {
  const [characters, setCharacters] = useState<any[]>([]);
  const [voices, setVoices] = useState<any[]>([]);

  useEffect(() => {
    api.getCharacters().then(setCharacters).catch(console.error);
    api.getVoices().then(setVoices).catch(console.error);
  }, []);

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold tracking-tight text-white">Character & Asset Library</h1>
        <p className="text-xs text-[#AAAAAA] mt-1">
          Manage reusable AI actor profiles, visual reference seeds, and synthetic voice studio profiles.
        </p>
      </div>

      {/* Characters Section */}
      <div className="space-y-4">
        <div className="flex items-center justify-between border-b border-[#2D2D2D] pb-2">
          <div className="flex items-center space-x-2">
            <Users className="w-4 h-4 text-[#FF0000]" />
            <h3 className="font-bold text-xs uppercase tracking-wider text-white">Persistent Characters</h3>
          </div>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-5">
          {characters.map((char) => (
            <div key={char.id} className="yt-card p-4 space-y-3 flex items-start space-x-3.5">
              <div className="w-16 h-16 rounded-xl overflow-hidden bg-black shrink-0 border border-[#3A3A3A]">
                <img src={char.avatar_image_url} alt="" className="w-full h-full object-cover" />
              </div>
              <div className="space-y-1">
                <h4 className="font-bold text-sm text-white">{char.name}</h4>
                <p className="text-[11px] text-[#3EA6FF]">{char.visual_style}</p>
                <p className="text-xs text-[#AAAAAA] line-clamp-2">{char.description}</p>
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Voice Profiles Section */}
      <div className="space-y-4 pt-4">
        <div className="flex items-center justify-between border-b border-[#2D2D2D] pb-2">
          <div className="flex items-center space-x-2">
            <Volume2 className="w-4 h-4 text-[#3EA6FF]" />
            <h3 className="font-bold text-xs uppercase tracking-wider text-white">Voice Profiles</h3>
          </div>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-5">
          {voices.map((voice) => (
            <div key={voice.id} className="yt-card p-4 space-y-2 flex items-center justify-between">
              <div>
                <h4 className="font-bold text-xs text-white">{voice.name}</h4>
                <p className="text-[11px] text-[#AAAAAA]">{voice.provider} • {voice.gender} ({voice.accent})</p>
              </div>
              {voice.is_default && (
                <span className="text-[10px] font-bold px-2 py-0.5 rounded bg-[#2BA640]/20 text-[#2BA640] border border-[#2BA640]/30">
                  DEFAULT
                </span>
              )}
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};
