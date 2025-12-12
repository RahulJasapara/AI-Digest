/**
 * Playwright scraper for fallback paper metadata extraction.
 * Used when APIs fail or are unavailable.
 */

const { chromium } = require('playwright');

/**
 * Scrape paper metadata from ArXiv page.
 * @param {string} arxivId - ArXiv ID
 * @returns {Promise<Object>} - Paper metadata
 */
async function scrapeArxiv(arxivId) {
  const browser = await chromium.launch({ headless: true });
  const page = await browser.newPage();
  
  try {
    const url = `https://arxiv.org/abs/${arxivId}`;
    await page.goto(url);
    await page.waitForLoadState('networkidle');
    
    // Extract title
    const title = await page.locator('h1.title').textContent();
    const cleanTitle = title ? title.replace('Title:', '').trim() : '';
    
    // Extract abstract
    const abstract = await page.locator('blockquote.abstract').textContent();
    const cleanAbstract = abstract ? abstract.replace('Abstract:', '').trim() : '';
    
    // Extract authors
    const authorElements = await page.locator('div.authors a').all();
    const authors = [];
    for (const elem of authorElements) {
      const name = await elem.textContent();
      if (name) authors.push(name.trim());
    }
    
    return {
      title: cleanTitle,
      abstract: cleanAbstract,
      authors: authors,
      url: url,
      arxiv_id: arxivId,
    };
  } finally {
    await browser.close();
  }
}

/**
 * Scrape paper metadata from Semantic Scholar page.
 * @param {string} paperId - Semantic Scholar paper ID
 * @returns {Promise<Object>} - Paper metadata
 */
async function scrapeSemanticScholar(paperId) {
  const browser = await chromium.launch({ headless: true });
  const page = await browser.newPage();
  
  try {
    const url = `https://www.semanticscholar.org/paper/${paperId}`;
    await page.goto(url);
    await page.waitForLoadState('networkidle');
    
    // Extract title
    const title = await page.locator('h1[data-test-id="paper-title"]').textContent();
    
    // Extract abstract
    const abstract = await page.locator('[data-test-id="abstract"]').textContent();
    
    // Extract authors
    const authorElements = await page.locator('[data-test-id="author-list"] a').all();
    const authors = [];
    for (const elem of authorElements) {
      const name = await elem.textContent();
      if (name) authors.push(name.trim());
    }
    
    return {
      title: title ? title.trim() : '',
      abstract: abstract ? abstract.trim() : '',
      authors: authors,
      url: url,
      semantic_scholar_id: paperId,
    };
  } finally {
    await browser.close();
  }
}

/**
 * Main function for command-line usage.
 */
async function main() {
  const args = process.argv.slice(2);
  
  if (args.length < 2) {
    console.log('Usage: node scraper.js <source> <id>');
    console.log('Sources: arxiv, semanticscholar');
    return;
  }
  
  const source = args[0];
  const id = args[1];
  
  try {
    let result;
    if (source === 'arxiv') {
      result = await scrapeArxiv(id);
    } else if (source === 'semanticscholar') {
      result = await scrapeSemanticScholar(id);
    } else {
      console.log('Invalid source. Use "arxiv" or "semanticscholar"');
      return;
    }
    
    console.log(JSON.stringify(result, null, 2));
  } catch (error) {
    console.error('Error:', error);
    process.exit(1);
  }
}

// Export functions
module.exports = {
  scrapeArxiv,
  scrapeSemanticScholar,
};

// Run if called directly
if (require.main === module) {
  main();
}

