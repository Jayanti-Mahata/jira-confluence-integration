# Jira/Confluence Integration

A Python tool to fetch Jira tickets and Confluence pages for AI context.

**Author:** Jayanti Mahata  
**Github:** @Jayanti-Mahata

## Quick Start

For complete documentation, see [docs/README.md](docs/README.md)

### Installation

```bash
# Install dependencies
pip install -r requirements.txt

# Run setup script (Windows)
.\scripts\setup.ps1

# Or manually configure
cp config/config.template.json config/config.json
# Edit config/config.json with your credentials
```

### Usage

```bash
# Fetch a Jira ticket
python context_fetcher.py --ticket PROJ-123

# Search Jira with JQL
python context_fetcher.py --search "project = PROJ"

# Fetch Confluence page
python context_fetcher.py --space DOC --page-title "API Documentation"

# Output as JSON
python context_fetcher.py --ticket PROJ-123 --format json --output ticket.json

# Output as Markdown
python context_fetcher.py --ticket PROJ-123 --format md --output ticket.md
```

## Project Structure

```
.
├── context_fetcher.py      # Main script
├── requirements.txt       # Python dependencies
├── config/               # Configuration files
├── scripts/             # Setup scripts
├── docs/                # Documentation
└── output/              # Generated output files
```

For detailed information, see [docs/README.md](docs/README.md)
