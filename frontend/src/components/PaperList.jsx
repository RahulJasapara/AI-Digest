import React from 'react';
import './PaperList.css';

const PaperList = ({ papers, onPaperClick, isLoading = false }) => {
  if (isLoading) {
    return (
      <div className="paper-list-loading">
        <p>Loading papers...</p>
      </div>
    );
  }

  if (!papers || papers.length === 0) {
    return (
      <div className="paper-list-empty">
        <p>No papers found. Try a different search query.</p>
      </div>
    );
  }

  return (
    <div className="paper-list">
      {papers.map((paper) => (
        <div
          key={paper.id}
          className="paper-item"
          onClick={() => onPaperClick && onPaperClick(paper)}
        >
          <div className="paper-header">
            <h3 className="paper-title">{paper.title}</h3>
            {paper.score !== undefined && (
              <span className="paper-score">
                Score: {paper.score.toFixed(3)}
              </span>
            )}
          </div>
          
          {paper.authors && paper.authors.length > 0 && (
            <div className="paper-authors">
              {paper.authors.join(', ')}
            </div>
          )}
          
          {paper.abstract && (
            <p className="paper-abstract">
              {paper.abstract.length > 200
                ? `${paper.abstract.substring(0, 200)}...`
                : paper.abstract}
            </p>
          )}
          
          <div className="paper-footer">
            {paper.arxiv_id && (
              <a
                href={`https://arxiv.org/abs/${paper.arxiv_id}`}
                target="_blank"
                rel="noopener noreferrer"
                className="paper-link"
                onClick={(e) => e.stopPropagation()}
              >
                ArXiv: {paper.arxiv_id}
              </a>
            )}
            {paper.url && (
              <a
                href={paper.url}
                target="_blank"
                rel="noopener noreferrer"
                className="paper-link"
                onClick={(e) => e.stopPropagation()}
              >
                View Paper
              </a>
            )}
          </div>
        </div>
      ))}
    </div>
  );
};

export default PaperList;

