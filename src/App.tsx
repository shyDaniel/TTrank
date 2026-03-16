import { Routes, Route } from 'react-router';
import Header from './components/layout/Header';
import Dashboard from './pages/Dashboard';
import Rankings from './pages/Rankings';
import PlayerProfile from './pages/PlayerProfile';
import Search from './pages/Search';

export default function App() {
  return (
    <div className="min-h-screen bg-[var(--bg-primary)]">
      <Header />
      <main className="max-w-7xl mx-auto px-4 py-6">
        <Routes>
          <Route path="/" element={<Dashboard />} />
          <Route path="/rankings" element={<Rankings />} />
          <Route path="/player/:id" element={<PlayerProfile />} />
          <Route path="/search" element={<Search />} />
        </Routes>
      </main>
    </div>
  );
}
