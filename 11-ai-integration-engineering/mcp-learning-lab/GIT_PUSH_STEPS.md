# First-time push to GitLab (delete this file afterwards)

1. On GitLab: New project -> Create blank project -> name `mcp-learning-lab`
   -> Visibility: Public -> UNTICK "Initialize repository with a README" -> Create.
2. In this folder:
```bash
git init -b main
git add .
git status                      # check that .env is NOT listed
git commit -m "Add MCP patterns lab: 9 examples, tests and CI"
git remote add origin https://gitlab.com/<your-username>/mcp-learning-lab.git
git push -u origin main
```
3. If asked for a password, use a Personal Access Token (GitLab -> Preferences -> Access tokens, scope `write_repository`).
4. Replace `YOUR NAME` in LICENSE, commit and push again, then check the green pipeline under Build -> Pipelines.
