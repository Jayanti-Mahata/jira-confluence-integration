# GitHub Push Instructions

Follow these steps to push your Jira/Confluence Integration project to GitHub.

## Step 1: Create a New GitHub Repository

1. Go to [https://github.com/new](https://github.com/new)
2. Repository name: `jira-confluence-integration` (or your preferred name)
3. Description: `A Python tool to fetch Jira tickets and Confluence pages for AI context`
4. Choose visibility: **Private** (recommended for tools with API access) or Public
5. **DO NOT** initialize with:
   - ❌ README (you already have one)
   - ❌ .gitignore (you already have one)
   - ❌ License (optional, add later if needed)
6. Click "Create repository"

## Step 2: Initialize Git Locally

Open PowerShell in your project directory:

```powershell
cd c:\Users\jayan\OneDrive\Documents\SDE_Switch_Prep\Projects\Jira_Confluenc_Integration
```

Initialize git repository:

```powershell
git init
```

## Step 3: Add Files to Git

Add all files to git:

```powershell
git add .
```

Verify what will be added (important - check that config/config.json is NOT listed):

```powershell
git status
```

**Expected output should show:**
- ✅ README.md
- ✅ context_fetcher.py
- ✅ requirements.txt
- ✅ .gitignore
- ✅ config/config.template.json
- ✅ scripts/setup.ps1
- ✅ docs/ (all files)
- ❌ config/config.json should NOT appear (protected by .gitignore)
- ❌ output/ should NOT appear (protected by .gitignore)

## Step 4: Commit Changes

Create your first commit:

```powershell
git commit -m "Initial commit: Jira/Confluence Integration tool"
```

## Step 5: Connect to GitHub Repository

Copy the repository URL from GitHub (choose HTTPS or SSH):

**HTTPS:**
```
https://github.com/YOUR_USERNAME/jira-confluence-integration.git
```

**SSH:**
```
git@github.com:YOUR_USERNAME/jira-confluence-integration.git
```

Add remote repository (replace with your URL):

```powershell
git remote add origin https://github.com/YOUR_USERNAME/jira-confluence-integration.git
```

Verify remote was added:

```powershell
git remote -v
```

## Step 6: Push to GitHub

Push your code to GitHub:

```powershell
git branch -M main
git push -u origin main
```

**If using HTTPS:** You'll be prompted for your GitHub username and password (or personal access token)

**If using SSH:** You'll be prompted for your SSH key passphrase

## Step 7: Verify on GitHub

1. Go to your GitHub repository page
2. Verify all files are present
3. **IMPORTANT:** Verify that `config/config.json` is NOT in the repository
4. Verify that `output/` folder is NOT in the repository
5. Verify that `config/config.template.json` IS present (with placeholder values)

## Step 8: Setup for Other Users

After pushing, users who clone your repository will need to:

1. Clone the repository:
   ```bash
   git clone https://github.com/YOUR_USERNAME/jira-confluence-integration.git
   cd jira-confluence-integration
   ```

2. Copy the template:
   ```bash
   cp config/config.template.json config/config.json
   ```

3. Edit `config/config.json` with their credentials

4. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

5. Run the tool:
   ```bash
   python context_fetcher.py --ticket PROJ-123
   ```

## Security Checklist Before Pushing

Verify these items are complete:

- [ ] `.gitignore` exists and contains `config/config.json`
- [ ] `.gitignore` contains `output/`
- [ ] `config/config.json` is NOT in git status
- [ ] No API tokens in any committed files
- [ ] `config/config.template.json` has placeholder values only
- [ ] Documentation mentions security best practices

## Troubleshooting

### Error: "fatal: remote origin already exists"

```powershell
git remote remove origin
git remote add origin https://github.com/YOUR_USERNAME/jira-confluence-integration.git
```

### Error: "Updates were rejected because remote contains work"

```powershell
git pull origin main --allow-unrelated-histories
git push origin main
```

### Error: Authentication Failed

- For HTTPS: Use a Personal Access Token instead of password
- Generate token at: https://github.com/settings/tokens
- Select "repo" scope

### Want to Change Repository Name Later

1. Go to repository Settings on GitHub
2. Change repository name
3. Update remote URL locally:
   ```powershell
   git remote set-url origin https://github.com/YOUR_USERNAME/NEW-NAME.git
   ```

## Post-Push Recommendations

1. **Add a License:** Consider adding a LICENSE file (MIT, Apache 2.0, etc.)
2. **Add Topics:** Add repository topics like `jira`, `confluence`, `python`, `ai`
3. **Enable Issues:** Allow users to report issues
4. **Add README Badge:** Include build status or version badges if applicable
5. **Create Releases:** Tag releases for version management

## Next Steps

After pushing, you can:
- Share the repository URL with your team
- Collaborate with pull requests
- Track issues and feature requests
- Set up GitHub Actions for CI/CD (optional)
