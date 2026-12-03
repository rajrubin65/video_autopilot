import React from 'react';
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { MainLayout } from './components/layout/MainLayout';
import { DashboardPage } from './pages/Dashboard/DashboardPage';
import { TrendsPage } from './pages/Trends/TrendsPage';
import { IdeasPage } from './pages/Ideas/IdeasPage';
import { ScriptsPage } from './pages/Scripts/ScriptsPage';
import { VideoLabPage } from './pages/VideoLab/VideoLabPage';
import { VideosPage } from './pages/Videos/VideosPage';
import { EditorPage } from './pages/Editor/EditorPage';
import { AssetsPage } from './pages/Assets/AssetsPage';
import { SchedulerPage } from './pages/Scheduler/SchedulerPage';
import { PublishingPage } from './pages/Publishing/PublishingPage';
import { AnalyticsPage } from './pages/Analytics/AnalyticsPage';
import { ProvidersPage } from './pages/Providers/ProvidersPage';
import { PromptsPage } from './pages/Prompts/PromptsPage';
import { SettingsPage } from './pages/Settings/SettingsPage';
import { VideoPipelinePage } from './pages/Pipelines/VideoPipelinePage';

export const App: React.FC = () => {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<MainLayout />}>
          <Route index element={<DashboardPage />} />
          <Route path="trends" element={<TrendsPage />} />
          <Route path="ideas" element={<IdeasPage />} />
          <Route path="scripts" element={<ScriptsPage />} />
          <Route path="video-lab" element={<VideoLabPage />} />
          <Route path="pipelines" element={<VideoPipelinePage />} />
          <Route path="videos" element={<VideosPage />} />
          <Route path="editor" element={<EditorPage />} />
          <Route path="assets" element={<AssetsPage />} />
          <Route path="scheduler" element={<SchedulerPage />} />
          <Route path="publishing" element={<PublishingPage />} />
          <Route path="analytics" element={<AnalyticsPage />} />
          <Route path="providers" element={<ProvidersPage />} />
          <Route path="prompts" element={<PromptsPage />} />
          <Route path="settings" element={<SettingsPage />} />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Route>
      </Routes>
    </BrowserRouter>
  );
};
