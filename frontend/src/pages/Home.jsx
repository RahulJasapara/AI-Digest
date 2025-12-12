import React, { useState } from 'react';
import SearchBar from '../components/SearchBar';
import PaperList from '../components/PaperList';
import { searchPapers } from '../utils/api';
import './Home.css';

const Home = ({ onPaperSelect }) => {
  const [papers, setPapers] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [query, setQuery] = useState('');

  const handleSearch = async (searchQuery) => {
    setQuery(searchQuery);
    setLoading(true);
    setError(null);
    
    try {
      const response = await searchPapers(searchQuery);
      setPapers(response.papers || []);
    } catch (err) {
      setError('Failed to search papers. Please try again.');
      console.error(err);
      setPapers([]);
    } finally {
      setLoading(false);
    }
  };

  const handlePaperClick = (paper) => {
    if (onPaperSelect) {
      onPaperSelect(paper);
    }
  };

  return (
    <div className="home-page">
      <div className="home-header">
        <h1>AI Digest</h1>
        <p className="subtitle">Search and summarize research papers</p>
      </div>

      <SearchBar onSearch={handleSearch} isLoading={loading} />

      {error && (
        <div className="error-message">{error}</div>
      )}

      {query && (
        <div className="search-results-header">
          <h2>Search Results for "{query}"</h2>
          {papers.length > 0 && (
            <p className="results-count">{papers.length} paper(s) found</p>
          )}
        </div>
      )}

      <PaperList
        papers={papers}
        onPaperClick={handlePaperClick}
        isLoading={loading}
      />
    </div>
  );
};

export default Home;

