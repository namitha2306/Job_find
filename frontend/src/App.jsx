import React, { useEffect, useState } from 'react';
import axios from 'axios';
import { Briefcase, MapPin, BrainCircuit, ExternalLink, Play, Filter, Globe2 } from 'lucide-react';
import './index.css';

const API_BASE = 'http://localhost:8000/api';

function App() {
  const [jobs, setJobs] = useState([]);
  const [loading, setLoading] = useState(false);
  
  // Unified Search State
  const [searchKeyword, setSearchKeyword] = useState('Machine Learning Engineer');
  const [searchLocation, setSearchLocation] = useState('Worldwide');
  const [searchExperience, setSearchExperience] = useState('Mid-Level');

  const fetchJobs = async () => {
    try {
      const res = await axios.get(`${API_BASE}/jobs/`);
      setJobs(res.data);
    } catch (e) {
      console.error(e);
    }
  };

  useEffect(() => {
    fetchJobs();
  }, []);

  const handleScrape = async () => {
    setLoading(true);
    try {
      await axios.post(`${API_BASE}/jobs/scrape`, {
        keywords: searchKeyword,
        location: searchLocation,
        experience: searchExperience
      });
      await fetchJobs();
    } catch (e) {
      console.error(e);
      alert("Error scraping jobs. Make sure the backend is running.");
    }
    setLoading(false);
  };

  const triggerApply = async (jobId) => {
    try {
      const dummyCV = "Experienced ML Engineer with 5 years in Python, PyTorch, and NLP. Built RAG systems.";
      await axios.post(`${API_BASE}/jobs/${jobId}/trigger-apply?user_cv=${encodeURIComponent(dummyCV)}`);
      await fetchJobs();
      alert("Assisted apply launched in background browser.");
    } catch (e) {
      console.error(e);
      alert("Ensure the backend API is running.");
    }
  };

  const filteredJobs = jobs.filter(job => {
    const locMatch = searchLocation.trim().toLowerCase() === 'worldwide' || 
                     searchLocation.trim() === '' || 
                     job.location.toLowerCase().includes(searchLocation.trim().toLowerCase());
                     
    const keyMatch = searchKeyword.trim() === '' || 
                     job.title.toLowerCase().includes(searchKeyword.trim().toLowerCase()) || 
                     job.company.toLowerCase().includes(searchKeyword.trim().toLowerCase()) ||
                     job.description.toLowerCase().includes(searchKeyword.trim().toLowerCase());
                     
    const expMatch = searchExperience === 'All' || job.experience_level === searchExperience;

    return locMatch && keyMatch && expMatch;
  });

  return (
    <div style={{ display: 'flex', height: '100vh', overflow: 'hidden' }}>
      <aside className="glass-panel" style={{ width: '260px', margin: '16px', padding: '24px', display: 'flex', flexDirection: 'column', gap: '24px' }}>
        <h1 style={{ fontSize: '1.5rem', fontWeight: 700, background: 'linear-gradient(to right, #6366f1, #a855f7)', WebkitBackgroundClip: 'text', WebkitTextFillColor: 'transparent', display: 'flex', alignItems: 'center', gap: '8px' }}>
          <BrainCircuit size={24} color="#6366f1" /> JobHunter
        </h1>
        <nav style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
          <div style={{ padding: '12px 16px', background: 'rgba(99,102,241,0.15)', borderLeft: '3px solid var(--primary)', borderRadius: '0 8px 8px 0', cursor: 'pointer', color: 'var(--text-main)' }}>Pipeline & Search</div>
          <div style={{ padding: '12px 16px', color: 'var(--text-muted)', cursor: 'pointer' }}>My Resumes</div>
          <div style={{ padding: '12px 16px', color: 'var(--text-muted)', cursor: 'pointer' }}>Analytics</div>
        </nav>
      </aside>

      <main style={{ flex: 1, padding: '16px 16px 16px 0', display: 'flex', flexDirection: 'column', gap: '16px', overflowY: 'auto' }}>
        
        {/* Unified Search & Filter Control */}
        <div className="glass-panel" style={{ padding: '24px', display: 'flex', gap: '16px', flexDirection: 'column' }}>
          <h3 style={{ fontSize: '1.2rem', marginBottom: '4px', display: 'flex', alignItems: 'center', gap: '8px' }}>
            <Globe2 size={24} color="var(--primary)" /> Smart Pipeline Manager
          </h3>
          <p style={{ color: 'var(--text-muted)', fontSize: '0.9rem', marginBottom: '8px' }}>Filters your saved jobs instantly. If no matches exist, hit live scrape to fetch them globally from the web.</p>
          <div style={{ display: 'flex', gap: '16px', alignItems: 'center', flexWrap: 'wrap' }}>
            <input 
              className="glass-select" 
              style={{flex: 1, padding: '14px', minWidth: '200px'}} 
              placeholder="Job Title or Keywords (e.g. AI Engineer)" 
              value={searchKeyword} 
              onChange={e => setSearchKeyword(e.target.value)} 
            />
            <input 
              className="glass-select" 
              style={{flex: 1, padding: '14px', minWidth: '200px'}} 
              placeholder="City, Country, or 'Worldwide'" 
              value={searchLocation} 
              onChange={e => setSearchLocation(e.target.value)} 
            />
            <select className="glass-select" style={{padding: '14px'}} value={searchExperience} onChange={e => setSearchExperience(e.target.value)}>
              <option value="All">All Experiences</option>
              <option value="Entry-Level">Entry-Level</option>
              <option value="Mid-Level">Mid-Level</option>
              <option value="Senior">Senior</option>
            </select>
            <button className="btn-primary" style={{padding: '14px 28px', minWidth: '220px'}} onClick={handleScrape} disabled={loading}>
              {loading ? 'Agent Scraping Web...' : 'Fetch More from Web'}
            </button>
          </div>
        </div>

        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: '16px' }}>
          <div className="glass-panel" style={{ padding: '20px' }}>
            <div style={{ color: 'var(--text-muted)', fontSize: '0.9rem', marginBottom: '8px' }}>Total Jobs Tracked</div>
            <div style={{ fontSize: '2.5rem', fontWeight: 700 }}>{jobs.length}</div>
          </div>
          <div className="glass-panel" style={{ padding: '20px' }}>
            <div style={{ color: 'var(--text-muted)', fontSize: '0.9rem', marginBottom: '8px' }}>Showing Currently</div>
            <div style={{ fontSize: '2.5rem', fontWeight: 700, color: 'var(--primary)' }}>{filteredJobs.length}</div>
          </div>
          <div className="glass-panel" style={{ padding: '20px' }}>
            <div style={{ color: 'var(--text-muted)', fontSize: '0.9rem', marginBottom: '8px' }}>Auto-Applied</div>
            <div style={{ fontSize: '2.5rem', fontWeight: 700, color: 'var(--success)' }}>
              {jobs.filter(j => j.status === 'In Progress').length}
            </div>
          </div>
        </div>

        <div className="glass-panel" style={{ flex: 1, padding: '24px', display: 'flex', flexDirection: 'column', gap: '16px', overflowY: 'auto' }}>
          {filteredJobs.length === 0 ? (
            <div style={{ textAlign: 'center', padding: '40px', color: 'var(--text-muted)' }}>
              <Globe2 size={48} opacity={0.5} style={{ margin: '0 auto 16px' }} />
              <p>No jobs found. Use the Live Scraper above to pull in real opportunities from around the world.</p>
            </div>
          ) : (
            filteredJobs.map(job => (
              <div key={job.id} style={{ background: 'rgba(255,255,255,0.03)', border: '1px solid rgba(255,255,255,0.05)', borderRadius: '12px', padding: '20px', display: 'flex', justifyContent: 'space-between', alignItems: 'center', transition: 'transform 0.2s ease' }} onMouseOver={e => e.currentTarget.style.transform = 'scale(1.01)'} onMouseOut={e => e.currentTarget.style.transform = 'scale(1)'}>
                <div>
                  <h4 style={{ fontSize: '1.2rem', marginBottom: '6px', color: '#fff' }}>{job.title}</h4>
                  <div style={{ display: 'flex', gap: '16px', color: 'var(--text-muted)', fontSize: '0.9rem', marginBottom: '12px', flexWrap: 'wrap' }}>
                    <span style={{ display: 'flex', alignItems: 'center', gap: '4px' }}><Briefcase size={14} /> {job.company}</span>
                    <span style={{ display: 'flex', alignItems: 'center', gap: '4px' }}><MapPin size={14} /> {job.location}</span>
                    <span style={{ background: 'rgba(99,102,241,0.2)', color: '#818cf8', padding: '2px 8px', borderRadius: '12px', fontSize: '0.8rem' }}>{job.experience_level}</span>
                    {job.is_remote && <span style={{ background: 'rgba(16, 185, 129, 0.2)', color: '#34d399', padding: '2px 8px', borderRadius: '12px', fontSize: '0.8rem' }}>Remote</span>}
                  </div>
                  <p style={{ fontSize: '0.95rem', color: '#cbd5e1', maxWidth: '800px', marginBottom: '12px', display: '-webkit-box', WebkitLineClamp: 2, WebkitBoxOrient: 'vertical', overflow: 'hidden' }}>
                    {job.description}
                  </p>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
                     <span style={{ color: job.status === 'Saved' ? 'var(--text-muted)' : 'var(--success)', fontWeight: 600, fontSize: '0.9rem' }}>Status: {job.status}</span>
                     {job.matcher_score && <span style={{ color: 'var(--primary)', fontSize: '0.9rem', fontWeight: 600 }}>AI Match Score: {job.matcher_score}%</span>}
                  </div>
                </div>
                <div style={{ display: 'flex', flexDirection: 'column', gap: '10px', minWidth: '140px' }}>
                  <button className="btn-primary" onClick={() => triggerApply(job.id)} style={{ padding: '10px 16px', width: '100%' }}>
                    <Play size={16} /> Assisted Apply
                  </button>
                  <a href={job.apply_link} target="_blank" rel="noreferrer" style={{ color: 'var(--text-muted)', textDecoration: 'none', fontSize: '0.9rem', display: 'flex', alignItems: 'center', gap: '4px', justifyContent: 'center' }}>
                    View Real JD <ExternalLink size={14} />
                  </a>
                </div>
              </div>
            ))
          )}
        </div>
      </main>
    </div>
  );
}

export default App;
