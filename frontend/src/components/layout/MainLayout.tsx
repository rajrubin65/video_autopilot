import React, { useEffect } from 'react';
import { Outlet } from 'react-router-dom';
import { Header } from './Header';
import { Sidebar } from './Sidebar';
import { useStudioStore } from '../../store/useStudioStore';
import { api } from '../../services/api';

export const MainLayout: React.FC = () => {
  const { sidebarExpanded, setCurrentChannel, setChannels } = useStudioStore();

  useEffect(() => {
    // Fetch channels on mount
    api.getChannels().then((data) => {
      if (data && data.length > 0) {
        setChannels(data);
        setCurrentChannel(data[0]);
      }
    }).catch(console.error);
  }, [setCurrentChannel, setChannels]);

  return (
    <div className="h-screen w-screen overflow-hidden bg-[#0F0F0F] text-[#F1F1F1] flex flex-col">
      {/* Fixed YouTube Studio Header */}
      <Header />

      {/* Main Workspace Area (Fixed height below header: calc(100vh - 3.5rem)) */}
      <div className="flex flex-1 mt-14 h-[calc(100vh-3.5rem)] overflow-hidden relative">
        {/* Left Sidebar */}
        <Sidebar />

        {/* Right Main Content Panel with smooth vertical scrolling */}
        <main
          id="main-scroll-container"
          className={`flex-1 h-full overflow-y-auto overflow-x-hidden p-6 transition-all duration-200 ${
            sidebarExpanded ? 'ml-64' : 'ml-[72px]'
          }`}
        >
          <div className="max-w-7xl mx-auto pb-20">
            <Outlet />
          </div>
        </main>
      </div>
    </div>
  );
};
