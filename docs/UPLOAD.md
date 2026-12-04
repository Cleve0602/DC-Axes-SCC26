# Upload to the existing team repository

1. Extract this ZIP. Review `PROVENANCE.md` and replace reconstructed files with the exact live export where possible. Add the final report and A0 poster to `docs/`.
2. Clone the existing team repository (do not overwrite or force-push existing work):

```bash
git clone TEAM_REPOSITORY_URL dc-axes-repo
cd dc-axes-repo
git switch -c campusgpt-project
```

3. Copy the extracted project contents into a new `CampusGPT/` directory inside the cloned repository, including `.gitignore`. This avoids replacing any existing team files.
4. Review `git status` and the staged diff for secrets and copyrighted materials.

```bash
git add CampusGPT/
git diff --cached --stat
git commit -m "Add CampusGPT edge AI implementation and experimental results"
git push -u origin campusgpt-project
```

5. Open a pull request on GitHub and merge through the team's usual review process. If the repository requires direct submission to its default branch, follow the team leader's approved process instead. No repository has been created or published by this package.
