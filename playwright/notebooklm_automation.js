/**
 * Playwright automation script for NotebookLM interaction.
 * This script automates the process of:
 * - Opening NotebookLM
 * - Pasting paper text
 * - Asking questions
 * - Retrieving answers
 */

const { chromium } = require('playwright');

/**
 * Open NotebookLM and create a new notebook.
 * @returns {Promise<{page: Page, browser: Browser}>}
 */
async function openNotebook() {
  const browser = await chromium.launch({ headless: false });
  const context = await browser.newContext();
  const page = await context.newPage();
  
  // Navigate to NotebookLM
  await page.goto('https://notebooklm.google.com');
  
  // Wait for page to load
  await page.waitForLoadState('networkidle');
  
  // Click "New Notebook" or similar button
  // Note: Selectors may need to be updated based on actual NotebookLM UI
  try {
    const newNotebookButton = page.locator('button:has-text("New Notebook"), button:has-text("Create"), [data-testid="new-notebook"]');
    if (await newNotebookButton.count() > 0) {
      await newNotebookButton.first().click();
      await page.waitForTimeout(2000);
    }
  } catch (e) {
    console.log('Could not find new notebook button, continuing...');
  }
  
  return { page, browser };
}

/**
 * Paste text into NotebookLM notebook.
 * @param {Page} page - Playwright page object
 * @param {string} text - Text to paste
 */
async function pasteTextIntoNotebook(page, text) {
  // Find the text input area
  // Note: Selectors may need to be updated based on actual NotebookLM UI
  const textArea = page.locator('textarea, [contenteditable="true"], [role="textbox"]').first();
  
  await textArea.click();
  await page.waitForTimeout(500);
  
  // Clear existing content
  await textArea.fill('');
  
  // Paste text
  await textArea.fill(text);
  await page.waitForTimeout(1000);
  
  // Look for "Add" or "Save" button
  const addButton = page.locator('button:has-text("Add"), button:has-text("Save"), button[type="submit"]');
  if (await addButton.count() > 0) {
    await addButton.first().click();
    await page.waitForTimeout(2000);
  }
}

/**
 * Ask a question in NotebookLM.
 * @param {Page} page - Playwright page object
 * @param {string} question - Question to ask
 * @returns {Promise<string>} - Answer from NotebookLM
 */
async function ask(page, question) {
  // Find the question input
  const questionInput = page.locator('input[type="text"], textarea, [contenteditable="true"]').filter({ hasText: /ask|question|chat/i }).first();
  
  // If no specific question input found, try general input
  const input = await questionInput.count() > 0 
    ? questionInput 
    : page.locator('input[type="text"], textarea, [contenteditable="true"]').last();
  
  await input.click();
  await input.fill(question);
  await page.waitForTimeout(500);
  
  // Submit question
  await page.keyboard.press('Enter');
  await page.waitForTimeout(3000); // Wait for response
  
  // Extract answer
  // Note: Selectors may need to be updated based on actual NotebookLM UI
  const answerElements = page.locator('[class*="response"], [class*="answer"], [class*="message"]').filter({ hasText: /.+/ });
  
  if (await answerElements.count() > 0) {
    const answer = await answerElements.last().textContent();
    return answer.trim();
  }
  
  return 'No answer found';
}

/**
 * Validate or refine a summary using NotebookLM.
 * @param {string} summary - Summary to validate
 * @param {string} paperText - Full paper text
 * @returns {Promise<string>} - Refined summary
 */
async function validateSummary(summary, paperText) {
  const { page, browser } = await openNotebook();
  
  try {
    // Paste paper text
    await pasteTextIntoNotebook(page, paperText);
    await page.waitForTimeout(2000);
    
    // Ask NotebookLM to validate/refine the summary
    const question = `Please review and refine the following summary of this paper. Ensure it is accurate, comprehensive, and highlights the key contributions:\n\n${summary}`;
    
    const refinedSummary = await ask(page, question);
    
    return refinedSummary;
  } finally {
    await browser.close();
  }
}

/**
 * Extract key points from paper using NotebookLM.
 * @param {string} paperText - Full paper text
 * @returns {Promise<string>} - Key points
 */
async function extractKeyPoints(paperText) {
  const { page, browser } = await openNotebook();
  
  try {
    await pasteTextIntoNotebook(page, paperText);
    await page.waitForTimeout(2000);
    
    const question = 'What are the main contributions and key findings of this research paper?';
    const keyPoints = await ask(page, question);
    
    return keyPoints;
  } finally {
    await browser.close();
  }
}

/**
 * Main function to run NotebookLM automation.
 * Can be called from command line or imported.
 */
async function main() {
  const args = process.argv.slice(2);
  
  if (args.length < 1) {
    console.log('Usage: node notebooklm_automation.js <command> [args...]');
    console.log('Commands:');
    console.log('  validate <summary> <paper_text> - Validate and refine summary');
    console.log('  extract <paper_text> - Extract key points');
    return;
  }
  
  const command = args[0];
  
  try {
    if (command === 'validate' && args.length >= 3) {
      const summary = args[1];
      const paperText = args[2];
      const result = await validateSummary(summary, paperText);
      console.log(result);
    } else if (command === 'extract' && args.length >= 2) {
      const paperText = args[1];
      const result = await extractKeyPoints(paperText);
      console.log(result);
    } else {
      console.log('Invalid command or arguments');
    }
  } catch (error) {
    console.error('Error:', error);
    process.exit(1);
  }
}

// Export functions for use as module
module.exports = {
  openNotebook,
  pasteTextIntoNotebook,
  ask,
  validateSummary,
  extractKeyPoints,
};

// Run if called directly
if (require.main === module) {
  main();
}

