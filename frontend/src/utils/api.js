import axios from 'axios';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000/api/v1';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

/**
 * Search for papers
 * @param {string} query - Search query
 * @param {number} limit - Maximum number of results
 * @returns {Promise<Object>} - Search response with papers
 */
export const searchPapers = async (query, limit = 10) => {
  const response = await api.get('/search', {
    params: { query, limit },
  });
  return response.data;
};

/**
 * Get summary for a paper
 * @param {number} paperId - Paper ID
 * @returns {Promise<Object>} - Summary object
 */
export const getSummary = async (paperId) => {
  const response = await api.post('/summarize', {
    paper_id: paperId,
  });
  return response.data;
};

/**
 * Summarize text directly
 * @param {string} text - Text to summarize
 * @returns {Promise<Object>} - Summary object
 */
export const summarizeText = async (text) => {
  const response = await api.post('/summarize', {
    text,
  });
  return response.data;
};

/**
 * Ingest paper from URL
 * @param {string} url - URL to paper
 * @returns {Promise<Object>} - Ingest response
 */
export const ingestFromURL = async (url) => {
  const response = await api.post('/ingest/url', {
    url,
  });
  return response.data;
};

/**
 * Ingest paper from ArXiv ID
 * @param {string} arxivId - ArXiv ID
 * @returns {Promise<Object>} - Ingest response
 */
export const ingestFromArxiv = async (arxivId) => {
  const response = await api.post(`/ingest/arxiv/${arxivId}`);
  return response.data;
};

/**
 * Ingest paper from PDF file
 * @param {File} file - PDF file
 * @returns {Promise<Object>} - Ingest response
 */
export const ingestFromPDF = async (file) => {
  const formData = new FormData();
  formData.append('file', file);
  
  const response = await api.post('/ingest/pdf', formData, {
    headers: {
      'Content-Type': 'multipart/form-data',
    },
  });
  return response.data;
};

export default api;

