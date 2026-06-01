#!/bin/bash
# One-command setup for the F&O Research Pipeline
# Run from project root: bash setup.sh

set -e

echo "================================================"
echo "F&O Research Pipeline — Setup"
echo "================================================"

# 1. Python venv
if [ ! -d "venv" ]; then
    echo "→ Creating virtual environment..."
    python3 -m venv venv
fi
source venv/bin/activate
echo "→ Activated venv: $(which python)"

# 2. Install dependencies
echo "→ Installing Python dependencies..."
pip install --upgrade pip --quiet
pip install -r requirements.txt

# 3. Playwright browsers
echo "→ Installing Playwright Chromium..."
playwright install chromium

# 4. .env
if [ ! -f ".env" ]; then
    echo "→ Creating .env from template..."
    cp .env.example .env
    echo "  ⚠ Edit .env with your API keys before running the pipeline."
fi

# 5. Initialize DB
echo "→ Initializing database..."
python run.py --init-db

# 6. Verify
echo "→ Verifying installation..."
python -c "
import scrapers.common
import scrapers.google_serp
import scrapers.blog_crawler
import scrapers.youtube_pull
import scrapers.quora_scrape
import scrapers.govt_sources
import agents.llm
import agents.claim_extractor
import agents.fact_checker
import agents.question_miner
import agents.pain_extractor
import agents.gap_identifier
import agents.article_drafter
import agents.qa_drafter
import agents.stats
import agents.orchestrator
print('✓ All required modules import cleanly')
"

echo ""
echo "================================================"
echo "Setup complete!"
echo "================================================"
echo ""
echo "Next steps:"
echo "  1. Edit .env and set GEMINI_API_KEY (get one at https://aistudio.google.com/apikey)"
echo "  2. Run the smoke test (2-4 min, ~\$0 on Gemini free tier):"
echo "     python run.py --smoke-test"
echo "  3. Or run the full pipeline:"
echo "     python run.py --phase all"
echo "  4. Monitor:"
echo "     python run.py --stats"
echo "     tail -f data/logs/*.jsonl"
echo ""
