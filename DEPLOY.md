# Putting it online
1. Run fetch_real_data.py first, so data/real.json exists.
2. Push the project to GitHub. Add the data file with: git add -f data/real.json
3. On a host that runs Dockerfiles (for example Render), create a web service from the repository.
4. Accounts and messages are lost on redeploy unless you attach a disk and set URBANHEAT_DB to a file on it.
