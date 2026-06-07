# Jira/Confluence Integration Setup Script for Windows
# This script helps you set up the integration tool
#
# Author: Jayanti Mahata
# Github: @Jayanti-Mahata

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Jira/Confluence Integration Setup" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Check Python installation
Write-Host "Checking Python installation..." -ForegroundColor Yellow
try {
    $pythonVersion = python --version 2>&1
    Write-Host "Found: $pythonVersion" -ForegroundColor Green
}
catch {
    Write-Host "Error: Python is not installed or not in PATH" -ForegroundColor Red
    Write-Host "Please install Python 3.7 or higher from https://www.python.org/downloads/" -ForegroundColor Yellow
    exit 1
}

# Install dependencies
Write-Host ""
Write-Host "Installing dependencies..." -ForegroundColor Yellow
try {
    pip install -r requirements.txt
    Write-Host "Dependencies installed successfully" -ForegroundColor Green
}
catch {
    Write-Host "Error: Failed to install dependencies" -ForegroundColor Red
    exit 1
}

# Check if config.json already exists
if (Test-Path "config\config.json") {
    Write-Host ""
    Write-Host "config/config.json already exists." -ForegroundColor Yellow
    $overwrite = Read-Host "Do you want to overwrite it? (y/N)"
    if ($overwrite -ne "y" -and $overwrite -ne "Y") {
        Write-Host "Keeping existing config/config.json" -ForegroundColor Green
        Write-Host ""
        Write-Host "Setup complete! You can now use the tool." -ForegroundColor Green
        Write-Host "Make sure your config/config.json has valid API tokens." -ForegroundColor Yellow
        exit 0
    }
}

# Copy template to config.json
Write-Host ""
Write-Host "Creating config/config.json from template..." -ForegroundColor Yellow
try {
    Copy-Item "config\config.template.json" "config\config.json"
    Write-Host "config/config.json created" -ForegroundColor Green
}
catch {
    Write-Host "Error: Failed to create config/config.json" -ForegroundColor Red
    Write-Host "Make sure config/config.template.json exists in the config/ directory" -ForegroundColor Yellow
    exit 1
}

# Prompt for configuration
Write-Host ""
Write-Host "Please provide your Jira and Confluence details:" -ForegroundColor Cyan
Write-Host ""

# Jira configuration
$jiraUrl = Read-Host "Jira URL (e.g., https://your-company.atlassian.net or https://jira.your-company.com)"
$jiraEmail = Read-Host "Jira email address"
Write-Host ""
Write-Host "Authentication type for Jira:" -ForegroundColor Yellow
Write-Host "  1. pat (Personal Access Token) - recommended for Server/self-hosted"
Write-Host "  2. basic (Basic auth with API token) - recommended for Cloud"
$jiraAuthType = Read-Host "Enter auth type (pat or basic) [default: auto-detect]"

# Auto-detect auth type if not provided
if ([string]::IsNullOrWhiteSpace($jiraAuthType)) {
    if ($jiraUrl -like "*atlassian.net") {
        $jiraAuthType = "basic"
        Write-Host "Auto-detected Cloud instance, using 'basic' auth" -ForegroundColor Green
    }
    else {
        $jiraAuthType = "pat"
        Write-Host "Auto-detected Server instance, using 'pat' auth" -ForegroundColor Green
    }
}

# Confluence configuration
Write-Host ""
$confluenceUrl = Read-Host "Confluence URL (e.g., https://your-company.atlassian.net or https://confluence.your-company.com)"
$confluenceEmail = Read-Host "Confluence email address"
Write-Host ""
Write-Host "Authentication type for Confluence:" -ForegroundColor Yellow
Write-Host "  1. pat (Personal Access Token) - recommended for Server/self-hosted"
Write-Host "  2. basic (Basic auth with API token) - recommended for Cloud"
$confluenceAuthType = Read-Host "Enter auth type (pat or basic) [default: auto-detect]"

# Auto-detect auth type if not provided
if ([string]::IsNullOrWhiteSpace($confluenceAuthType)) {
    if ($confluenceUrl -like "*atlassian.net") {
        $confluenceAuthType = "basic"
        Write-Host "Auto-detected Cloud instance, using 'basic' auth" -ForegroundColor Green
    }
    else {
        $confluenceAuthType = "pat"
        Write-Host "Auto-detected Server instance, using 'pat' auth" -ForegroundColor Green
    }
}

# Update config.json
Write-Host ""
Write-Host "Updating config/config.json..." -ForegroundColor Yellow
try {
    $config = Get-Content "config\config.json" -Raw | ConvertFrom-Json
    
    $config.jira.url = $jiraUrl
    $config.jira.email = $jiraEmail
    $config.jira.auth_type = $jiraAuthType
    
    $config.confluence.url = $confluenceUrl
    $config.confluence.email = $confluenceEmail
    $config.confluence.auth_type = $confluenceAuthType
    
    $config | ConvertTo-Json -Depth 10 | Set-Content "config\config.json"
    Write-Host "config/config.json updated successfully" -ForegroundColor Green
}
catch {
    Write-Host "Error: Failed to update config.json" -ForegroundColor Red
    exit 1
}

# Instructions for adding tokens
Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "IMPORTANT: Add Your API Tokens" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "You need to add your API tokens to config.json:" -ForegroundColor Yellow
Write-Host ""

if ($jiraAuthType -eq "basic") {
    Write-Host "For Jira (Cloud):" -ForegroundColor Yellow
    Write-Host "  1. Go to: https://id.atlassian.com/manage-profile/security/api-tokens"
    Write-Host "  2. Create a new API token"
    Write-Host "  3. Copy the token and paste it into config.json under jira.api_token"
    Write-Host ""
}
else {
    Write-Host "For Jira (Server):" -ForegroundColor Yellow
    Write-Host "  1. Log in to your Jira instance"
    Write-Host "  2. Go to your profile -> Personal Access Tokens"
    Write-Host "  3. Create a new token"
    Write-Host "  4. Copy the token and paste it into config.json under jira.api_token"
    Write-Host ""
}

if ($confluenceAuthType -eq "basic") {
    Write-Host "For Confluence (Cloud):" -ForegroundColor Yellow
    Write-Host "  1. Go to: https://id.atlassian.com/manage-profile/security/api-tokens"
    Write-Host "  2. Create a new API token"
    Write-Host "  3. Copy the token and paste it into config.json under confluence.api_token"
    Write-Host ""
}
else {
    Write-Host "For Confluence (Server):" -ForegroundColor Yellow
    Write-Host "  1. Log in to your Confluence instance"
    Write-Host "  2. Go to your profile -> Personal Access Tokens"
    Write-Host "  3. Create a new token"
    Write-Host "  4. Copy the token and paste it into config.json under confluence.api_token"
    Write-Host ""
}

# Ask if user wants to test connection
Write-Host "After adding your tokens, you can test the connection." -ForegroundColor Yellow
$testConnection = Read-Host "Have you added your API tokens? (y/N)"

if ($testConnection -eq "y" -or $testConnection -eq "Y") {
    Write-Host ""
    Write-Host "Testing Jira connection..." -ForegroundColor Yellow
    python context_fetcher.py --config config.json --ticket TEST-000 2>$null
    if ($LASTEXITCODE -eq 0) {
        Write-Host "Jira connection successful!" -ForegroundColor Green
    }
    else {
        Write-Host "Jira connection test failed (this is expected if TEST-000 doesn't exist)" -ForegroundColor Yellow
        Write-Host "If you see authentication errors, check your tokens and auth_type" -ForegroundColor Yellow
    }
    
    Write-Host ""
    Write-Host "Testing Confluence connection..." -ForegroundColor Yellow
    python context_fetcher.py --config config.json --space TEST --page-title "Test" 2>$null
    if ($LASTEXITCODE -eq 0) {
        Write-Host "Confluence connection successful!" -ForegroundColor Green
    }
    else {
        Write-Host "Confluence connection test failed (this is expected if the page doesn't exist)" -ForegroundColor Yellow
        Write-Host "If you see authentication errors, check your tokens and auth_type" -ForegroundColor Yellow
    }
}

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Setup Complete!" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Your config.json has been created with your settings." -ForegroundColor Green
Write-Host "Make sure you've added your API tokens before using the tool." -ForegroundColor Yellow
Write-Host ""
Write-Host "Usage examples:" -ForegroundColor Cyan
Write-Host "  python context_fetcher.py --ticket PROJ-123"
Write-Host "  python context_fetcher.py --search 'project = PROJ'"
Write-Host "  python context_fetcher.py --space DOC --page-title 'API Docs'"
Write-Host ""
Write-Host "For more information, see README.md" -ForegroundColor Yellow
