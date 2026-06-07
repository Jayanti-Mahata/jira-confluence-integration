# Security Policy

## Sensitive Data Protection

This project handles sensitive authentication credentials for Jira and Confluence. Follow these security best practices:

### Protected Files

The following files contain sensitive data and are **excluded from version control**:

- `config/config.json` - Contains actual API tokens and credentials
- `output/` - Contains generated output files that may contain sensitive ticket data

These files are protected by `.gitignore` and will **not** be pushed to GitHub.

### Configuration Template

The `config/config.template.json` file contains placeholder values and is safe to include in version control:

- `YOUR_TOKEN_HERE` - Placeholder for API tokens
- `your-email@company.com` - Placeholder for email addresses
- `https://your-jira-url.com` - Placeholder for URLs

### Encryption Recommendations

For enhanced security, consider encrypting your `config/config.json` file:

#### Option 1: Environment Variables (Recommended)

Store sensitive values as environment variables instead of in config files:

```powershell
# Windows
$env:JIRA_API_TOKEN="your-token-here"
$env:CONFLUENCE_API_TOKEN="your-token-here"

# Linux/Mac
export JIRA_API_TOKEN="your-token-here"
export CONFLUENCE_API_TOKEN="your-token-here"
```

Then modify the script to read from environment variables.

#### Option 2: Encrypted Config File

Use a tool like `ansible-vault` or `git-crypt` to encrypt the config file:

```bash
# Using ansible-vault
ansible-vault encrypt config/config.json

# Decrypt when needed
ansible-vault decrypt config/config.json
```

#### Option 3: Secrets Manager

For production use, consider using a secrets manager like:

- AWS Secrets Manager
- Azure Key Vault
- HashiCorp Vault

### API Token Security

- **Never commit API tokens** to version control
- **Rotate tokens regularly** (every 90 days recommended)
- **Use scoped tokens** with minimum required permissions
- **Revoke compromised tokens** immediately
- **Don't share tokens** via email or chat

### Output File Security

Generated output files may contain:

- Ticket descriptions and comments
- User information (names, emails)
- Project details

**Recommendations:**

- Review output files before sharing
- Clean output/ directory regularly
- Don't commit output files to version control
- Be cautious when sharing output files externally

### Reporting Security Issues

If you discover a security vulnerability in this project, please:

1. Do not create a public issue
2. Contact the maintainer on GitHub: @Jayanti-Mahata
3. Provide details of the vulnerability
4. Allow time for the issue to be addressed before disclosure

### Security Checklist

Before pushing to GitHub, verify:

- [ ] `config/config.json` is NOT committed
- [ ] No API tokens in any committed files
- [ ] No hardcoded credentials in code
- [ ] `.gitignore` is properly configured
- [ ] Output directory is clean
- [ ] Environment variables are used for sensitive data (optional but recommended)
- [ ] Documentation doesn't contain real credentials

### Current Security Status

✅ **Safe to Push:**

- All sensitive data is in `config/config.json` (excluded by .gitignore)
- Template file uses placeholders only
- No hardcoded credentials in code
- .gitignore properly configured

⚠️ **Recommended Enhancements:**

- Consider using environment variables for credentials
- Add token rotation schedule
- Implement secrets manager for production use
