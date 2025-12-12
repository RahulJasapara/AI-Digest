import React, { useState } from 'react';
import './SummaryCard.css';

const SummaryCard = ({ summary, title = 'Summary' }) => {
  const [expanded, setExpanded] = useState(false);

  if (!summary) {
    return null;
  }

  const isLong = summary.length > 300;
  const displayText = expanded || !isLong ? summary : `${summary.substring(0, 300)}...`;

  return (
    <div className="summary-card">
      <div className="summary-header">
        <h3>{title}</h3>
        {isLong && (
          <button
            className="expand-button"
            onClick={() => setExpanded(!expanded)}
          >
            {expanded ? 'Show Less' : 'Show More'}
          </button>
        )}
      </div>
      <div className="summary-content">
        <p>{displayText}</p>
      </div>
    </div>
  );
};

export default SummaryCard;

