import React, { useState, useEffect } from 'react';
import SummaryCard from './SummaryCard';
import './PaperViewer.css';
import { getSummary } from '../utils/api';

const PaperViewer = ({ paper, onBack }) => {
  const [summary, setSummary] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  useEffect(() => {
    if (paper && paper.id) {
      loadSummary();
    }
  }, [paper]);

  const loadSummary = async () => {
    setLoading(true);
    setError(null);
    try {
      const summaryData = await getSummary(paper.id);
      setSummary(summaryData);
    } catch (err) {
      setError('Failed to load summary. Please try again.');
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  if (!paper) {
    return null;
  }

  return (
    <div className="paper-viewer">
      <button className="back-button" onClick={onBack}>
        ← Back to Search
      </button>

      <div className="paper-viewer-content">
        <div className="paper-metadata">
          <h1 className="paper-title">{paper.title}</h1>
          
          {paper.authors && paper.authors.length > 0 && (
            <div className="paper-authors">
              <strong>Authors:</strong> {paper.authors.join(', ')}
            </div>
          )}

          <div className="paper-links">
            {paper.arxiv_id && (
              <a
                href={`https://arxiv.org/abs/${paper.arxiv_id}`}
                target="_blank"
                rel="noopener noreferrer"
                className="paper-link"
              >
                View on ArXiv
              </a>
            )}
            {paper.url && (
              <a
                href={paper.url}
                target="_blank"
                rel="noopener noreferrer"
                className="paper-link"
              >
                View Original
              </a>
            )}
          </div>

          {paper.abstract && (
            <div className="paper-abstract-section">
              <h2>Abstract</h2>
              <p>{paper.abstract}</p>
            </div>
          )}
        </div>

        <div className="summaries-section">
          <h2>Summaries</h2>
          
          {loading && (
            <div className="loading-message">Generating summaries...</div>
          )}
          
          {error && (
            <div className="error-message">{error}</div>
          )}
          
          {summary && (
            <>
              {summary.short && (
                <SummaryCard summary={summary.short} title="Short Summary" />
              )}
              {summary.detailed && (
                <SummaryCard summary={summary.detailed} title="Detailed Summary" />
              )}
              {summary.prioritized && (
                <SummaryCard summary={summary.prioritized} title="Prioritized Summary" />
              )}
              {summary.notebooklm_refined && (
                <SummaryCard
                  summary={summary.notebooklm_refined}
                  title="NotebookLM Refined Summary"
                />
              )}
            </>
          )}
        </div>
      </div>
    </div>
  );
};

export default PaperViewer;

