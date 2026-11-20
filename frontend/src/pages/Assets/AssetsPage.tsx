import React, { useState, useEffect } from 'react';
import { api } from '../../services/api';
import { Users, Volume2, Plus, Sparkles, X } from 'lucide-react';

export const AssetsPage: React.FC = () => {
  const [characters, setCharacters] = useState<any[]>([]);
  const [voices, setVoices] = useState<any[]>([]);
  const [showAddChar, setShowAddChar] = useState(false);
  const [name, setName] = useState('');
  const [description, setDescription] = useState('');
  const [visualStyle, setVisualStyle] = useState('Cinematic Photorealistic');
  const [avatarUrl, setAvatarUrl] = useState('');

  const fetchAssets = () => {
    api.getCharacters().then(setCharacters).catch(console.error);
    api.getVoices().then(setVoices).catch(console.error);
  };

  useEffect(() => {
    fetchAssets();
  }, []);

  const handleAddCharacter = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      const res = await fetch('/api/v1/assets/characters', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          name,
          description,
          visual_style: visualStyle,
          avatar_image_url: avatarUrl || 'https://images.unsplash.com/photo-1534528741775-53994a69daeb?w=400',
        }),
      });
      if (res.ok) {
        setName('');
        setDescription('');
        setShowAddChar(false);
        fetchAssets();
      }
    } catch (e) {
      console.error(e);
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-white">Character & Asset Library</h1>
          <p className="text-xs text-[#AAAAAA] mt-1">
            Manage reusable AI character profiles, prompt seed anchors, and synthetic voice studio profiles.
          </p>
        </div>

        <button
          onClick={() => setShowAddChar(true)}
          className="yt-btn-primary text-xs flex items-center space-x-1.5"
        >
          <Plus className="w-3.5 h-3.5" />
          <span>Add Custom Character</span>
        </button>
      </div>

      {/* Characters Section */}
      <div className="space-y-4">
        <div className="flex items-center justify-between border-b border-[#2D2D2D] pb-2">
          <div className="flex items-center space-x-2">
            <Users className="w-4 h-4 text-[#FF0000]" />
            <h3 className="font-bold text-xs uppercase tracking-wider text-white">Registered Characters</h3>
          </div>
          <span className="text-xs text-[#AAAAAA]">{characters.length} Characters</span>
        </div>

        {characters.length === 0 ? (
          <div className="yt-card p-12 text-center space-y-2 rounded-2xl">
            <Users className="w-10 h-10 text-[#AAAAAA] mx-auto opacity-40 mb-2" />
            <p className="text-xs text-white font-medium">No characters registered yet.</p>
            <p className="text-xs text-[#AAAAAA]">Click "Add Custom Character" to configure persistent persona prompts.</p>
          </div>
        ) : (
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
        )}
      </div>

      {/* Add Character Modal */}
      {showAddChar && (
        <div className="fixed inset-0 bg-black/80 backdrop-blur-sm z-50 flex items-center justify-center p-4">
          <div className="bg-[#1F1F1F] border border-[#3F3F3F] rounded-2xl max-w-md w-full p-6 space-y-4 shadow-2xl">
            <div className="flex items-center justify-between">
              <h3 className="font-bold text-sm text-white">Add Persistent Character</h3>
              <button onClick={() => setShowAddChar(false)} className="text-[#AAAAAA] hover:text-white">
                <X className="w-4 h-4" />
              </button>
            </div>
            <form onSubmit={handleAddCharacter} className="space-y-3 text-xs">
              <div className="space-y-1">
                <label className="text-[#AAAAAA]">Character Name</label>
                <input
                  type="text"
                  required
                  value={name}
                  onChange={(e) => setName(e.target.value)}
                  placeholder="e.g. Maya Chen"
                  className="w-full bg-[#121212] border border-[#383838] rounded-xl px-3 py-2 text-white"
                />
              </div>
              <div className="space-y-1">
                <label className="text-[#AAAAAA]">Visual Style & Description</label>
                <textarea
                  rows={3}
                  required
                  value={description}
                  onChange={(e) => setDescription(e.target.value)}
                  placeholder="Senior software architect wearing minimalist tech jacket..."
                  className="w-full bg-[#121212] border border-[#383838] rounded-xl p-2.5 text-white"
                />
              </div>
              <div className="space-y-1">
                <label className="text-[#AAAAAA]">Reference Image URL</label>
                <input
                  type="url"
                  value={avatarUrl}
                  onChange={(e) => setAvatarUrl(e.target.value)}
                  placeholder="https://images.unsplash.com/..."
                  className="w-full bg-[#121212] border border-[#383838] rounded-xl px-3 py-2 text-white"
                />
              </div>
              <div className="flex justify-end space-x-2 pt-2">
                <button
                  type="button"
                  onClick={() => setShowAddChar(false)}
                  className="yt-btn-secondary text-xs"
                >
                  Cancel
                </button>
                <button type="submit" className="yt-btn-primary text-xs">
                  Save Character
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
};
