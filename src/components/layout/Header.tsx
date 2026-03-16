import { useState, useRef, useEffect } from 'react';
import { Link, useNavigate } from 'react-router';
import { usePlayerSearch } from '../../hooks/usePlayerIndex';
import { countryFlag } from '../../lib/formatters';

export default function Header() {
  const navigate = useNavigate();
  const { query, setQuery, results } = usePlayerSearch();
  const [showResults, setShowResults] = useState(false);
  const ref = useRef<HTMLDivElement>(null);

  useEffect(() => {
    function handleClickOutside(e: MouseEvent) {
      if (ref.current && !ref.current.contains(e.target as Node)) {
        setShowResults(false);
      }
    }
    document.addEventListener('mousedown', handleClickOutside);
    return () => document.removeEventListener('mousedown', handleClickOutside);
  }, []);

  return (
    <header className="bg-[var(--bg-secondary)] border-b border-[var(--border)] sticky top-0 z-50">
      <div className="max-w-7xl mx-auto px-4 h-14 flex items-center gap-6">
        <Link to="/" className="text-xl font-bold text-white hover:no-underline flex items-center gap-2">
          <span className="text-2xl">🏓</span>
          <span>TTrank</span>
        </Link>

        <nav className="hidden md:flex items-center gap-4 text-sm">
          <Link to="/" className="text-[var(--text-secondary)] hover:text-white">Dashboard</Link>
          <Link to="/rankings" className="text-[var(--text-secondary)] hover:text-white">Rankings</Link>
        </nav>

        <div className="flex-1" />

        <div ref={ref} className="relative w-64">
          <input
            type="text"
            value={query}
            onChange={e => { setQuery(e.target.value); setShowResults(true); }}
            onFocus={() => setShowResults(true)}
            placeholder="Search players..."
            className="w-full bg-[var(--bg-primary)] text-[var(--text-primary)] border border-[var(--border)] rounded-lg px-3 py-1.5 text-sm placeholder:text-[var(--text-secondary)] focus:outline-none focus:border-[var(--accent)]"
          />
          {showResults && results.length > 0 && (
            <div className="absolute top-full left-0 right-0 mt-1 bg-[var(--bg-secondary)] border border-[var(--border)] rounded-lg shadow-xl max-h-80 overflow-y-auto">
              {results.map(p => (
                <button
                  key={p.id}
                  className="w-full px-3 py-2 text-left hover:bg-[var(--bg-primary)] flex items-center gap-2 text-sm"
                  onClick={() => {
                    navigate(`/player/${p.id}`);
                    setShowResults(false);
                    setQuery('');
                  }}
                >
                  <span>{countryFlag(p.country)}</span>
                  <span className="text-white">{p.name}</span>
                  {p.current_rank && (
                    <span className="text-[var(--text-secondary)] text-xs ml-auto">#{p.current_rank}</span>
                  )}
                </button>
              ))}
            </div>
          )}
        </div>
      </div>
    </header>
  );
}
