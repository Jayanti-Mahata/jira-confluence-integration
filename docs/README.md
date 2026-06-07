# Jira/Confluence Integration

A Python tool to fetch Jira tickets and Confluence pages for AI context. This tool enables AI assistants to automatically retrieve relevant information from your Jira and Confluence instances when you ask questions about tickets or documentation.

**Author:** Jayanti Mahata  
**Github:** @Jayanti-Mahata

## Features

- **Jira Integration**: Fetch ticket details including description, status, assignee, subtasks, comments, linked issues, and custom fields
- **Confluence Integration**: Retrieve pages by space and title
- **Flexible Authentication**: Supports both Personal Access Token (PAT) and Basic authentication
- **Cloud & Server Support**: Works with both Atlassian Cloud (\*-atlassian.net) and self-hosted Server instances
- **SSL Handling**: Supports both valid and self-signed SSL certificates
- **JQL Search**: Search Jira using Jira Query Language (JQL)
- **Multiple Output Options**: Display to stdout or save to file

## Quick Start

### 1. Run the Setup Script

**Windows:**

```powershell
.\scripts\setup.ps1
```

**Unix/Linux/Mac:**

```bash
chmod +x scripts/setup.sh
./scripts/setup.sh
```

The setup script will:

- Check Python installation
- Install dependencies
- Create `config/config.json` from the template
- Prompt for your Jira and Confluence URLs and email
- Guide you through adding your API tokens

### 2. Add Your API Tokens

After running the setup script, edit `config/config.json` and add your API tokens:

- **For Cloud instances**: Use Basic authentication with API token
- **For Server instances**: Use PAT (Personal Access Token)

### 3. Start Using It

Now you can ask your AI assistant questions about tickets, and it will automatically fetch the context!

## Getting API Tokens

### Atlassian Cloud

1. Go to [https://id.atlassian.com/manage-profile/security/api-tokens](https://id.atlassian.com/manage-profile/security/api-tokens)
2. Click "Create API token"
3. Label it (e.g., "Jira Integration")
4. Copy the token and paste it into `config/config.json`
5. Set `auth_type` to `"basic"` for Cloud instances

### Atlassian Server (Self-hosted)

1. Log in to your Jira/Confluence instance
2. Go to your profile → Personal Access Tokens
3. Create a new token
4. Copy the token and paste it into `config/config.json`
5. Set `auth_type` to `"pat"` for Server instances

## Configuration

Edit `config/config.json` with your credentials:

```json
{
  "jira": {
    "url": "https://your-jira-url.com",
    "email": "your-email@company.com",
    "api_token": "YOUR_TOKEN_HERE",
    "auth_type": "pat"
  },
  "confluence": {
    "url": "https://your-confluence-url.com",
    "email": "your-email@company.com",
    "api_token": "YOUR_TOKEN_HERE",
    "auth_type": "pat"
  }
}
```

### Authentication Types

- **`pat`**: Personal Access Token (recommended for Server/self-hosted instances)
- **`basic`**: Basic authentication with email and API token (recommended for Cloud instances)

The tool will auto-detect Cloud vs Server from your URL and suggest the appropriate auth type.

## Usage

### Fetch a Single Jira Ticket

```bash
python context_fetcher.py --ticket PROJ-123
```

### Search Jira with JQL

```bash
python context_fetcher.py --search "project = PROJ AND status = 'In Progress'"
```

### Fetch a Confluence Page

```bash
python context_fetcher.py --space DOC --page-title "API Documentation"
```

### Save Output to File

```bash
# Save as text (default)
python context_fetcher.py --ticket PROJ-123 --output ticket_info.txt

# Save as JSON
python context_fetcher.py --ticket PROJ-123 --format json --output ticket.json

# Save as Markdown
python context_fetcher.py --ticket PROJ-123 --format md --output ticket.md
```

### Specify Custom Config File

```bash
python context_fetcher.py --config /path/to/config/config.json --ticket PROJ-123
```

## AI Workflow

When using this with an AI assistant:

1. **You ask**: "Help me understand ticket PROJ-123"
2. **AI automatically runs**: `python context_fetcher.py --ticket PROJ-123`
3. **AI reads the output** and provides analysis, test cases, or assistance

The AI can also request specific output formats:

- "Fetch ticket PROJ-123 as JSON" → `python context_fetcher.py --ticket PROJ-123 --format json`
- "Fetch ticket PROJ-123 as Markdown" → `python context_fetcher.py --ticket PROJ-123 --format md`

## Troubleshooting

### Config File Not Found

**Error**: `Configuration file 'config.json' not found.`

**Solution**:

```bash
# Copy the template to create config/config.json
cp config/config.template.json config/config.json
# Then edit config/config.json with your credentials
```

### 401 Unauthorized

**Error**: `Error connecting to Jira: 401 Unauthorized`

**Solutions**:

- Verify your API token is correct
- Check that `auth_type` matches your instance:
  - Cloud (\*-atlassian.net): Use `"auth_type": "basic"`
  - Server (self-hosted): Use `"auth_type": "pat"`
- Ensure your email is correct

### SSL Certificate Errors

**Error**: SSL verification failed

**Solutions**:

- For self-signed certificates, the tool automatically sets `verify_ssl=False` for PAT authentication
- If using Basic auth with self-signed certificates, you may need to modify the code to set `verify_ssl=False`
- Ensure your certificate is valid if using a public CA

### Connection Errors

**Error**: Unable to connect to Jira/Confluence

**Solutions**:

- Verify the URL is correct and accessible
- Check your network connection
- Ensure you can access the URL in a browser
- Check if a VPN is required

### Ticket Not Found

**Error**: Ticket PROJ-123 not found

**Solutions**:

- Verify the ticket key is correct
- Ensure you have permission to view the ticket
- Check that you're connected to the correct Jira instance

## Requirements

- Python 3.7 or higher
- atlassian-python-api >= 4.0.0

## Output Formats

The tool supports three output formats:

- **text** (default): Plain text output with clear section headers
- **json**: Structured JSON format for programmatic processing
- **md**: Markdown format for documentation and readability

### Usage Examples

```bash
# Text output (default)
python context_fetcher.py --ticket PROJ-123 --output ticket.txt

# JSON output
python context_fetcher.py --ticket PROJ-123 --format json --output ticket.json

# Markdown output
python context_fetcher.py --ticket PROJ-123 --format md --output ticket.md

# JSON output for search results
python context_fetcher.py --search "project = PROJ" --format json --output results.json
```

Output files are automatically saved with the appropriate extension based on the selected format.

## Project Structure

```
.
├── context_fetcher.py      # Main script for fetching data
├── requirements.txt       # Python dependencies
├── config/               # Configuration files
│   ├── config.template.json    # Configuration template
│   └── config.json            # Your actual configuration (created from template)
├── scripts/             # Setup and utility scripts
│   ├── setup.ps1             # Windows setup script
│   └── setup.sh              # Unix setup script
├── docs/                # Documentation
│   ├── README.md             # This file
│   └── project-requirement.txt  # Project requirements
└── output/              # Generated output files (JSON, MD, TXT)
```

## License

This tool is provided as-is for integration with AI assistants.

## Security

For security best practices and sensitive data protection, see [docs/SECURITY.md](docs/SECURITY.md)

**Important:** Never commit `config/config.json` to version control as it contains your API tokens. Use the provided `config/config.template.json` as a starting point.

## Use Cases

For real-world use cases and implementation examples, see [docs/USE_CASES.md](docs/USE_CASES.md)

This tool can be used for:

- AI-powered development assistance
- Automated documentation generation
- Release notes generation
- Impact analysis
- Knowledge base integration
- Compliance and auditing
- Team onboarding
- Bug triage and analysis
- Project status reporting
- Cross-team collaboration
