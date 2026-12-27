import { lazy } from 'react';
import { BrowserRouter, Route, Routes } from 'react-router';
import { NotFound, Shell } from './Shell';

const Overview = lazy(() => import('../pages/Overview'));
const Predict = lazy(() => import('../pages/Predict'));
const Physics = lazy(() => import('../pages/Physics'));
const Validation = lazy(() => import('../pages/Validation'));
const Dashboard = lazy(() => import('../pages/Dashboard'));
const Compare = lazy(() => import('../pages/Compare'));
const Wettability = lazy(() => import('../pages/Wettability'));
const Design = lazy(() => import('../pages/Design'));
const Sem = lazy(() => import('../pages/Sem'));
const Data = lazy(() => import('../pages/Data'));
const Research = lazy(() => import('../pages/Research'));
const Phenomena = lazy(() => import('../pages/Phenomena'));
const Cfd = lazy(() => import('../pages/Cfd'));
const Video = lazy(() => import('../pages/Video'));
const Runs = lazy(() => import('../pages/Runs'));

export function AppRoutes() {
  return (
    <Routes>
      <Route element={<Shell />}>
        <Route index element={<Overview />} />
        <Route path="predict" element={<Predict />} />
        <Route path="physics" element={<Physics />} />
        <Route path="validation" element={<Validation />} />
        <Route path="dashboard" element={<Dashboard />} />
        <Route path="compare" element={<Compare />} />
        <Route path="wettability" element={<Wettability />} />
        <Route path="design" element={<Design />} />
        <Route path="sem" element={<Sem />} />
        <Route path="data" element={<Data />} />
        <Route path="research" element={<Research />} />
        <Route path="phenomena" element={<Phenomena />} />
        <Route path="cfd" element={<Cfd />} />
        <Route path="video" element={<Video />} />
        <Route path="runs" element={<Runs />} />
        <Route path="*" element={<NotFound />} />
      </Route>
    </Routes>
  );
}

export function App() { return <BrowserRouter><AppRoutes /></BrowserRouter> }
