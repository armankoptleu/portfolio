# Arman Koptleu — Data Analytics Portfolio

Open `index.html` to preview. The site is static and needs no server or login.

## Publication
Create a public GitHub repository named `portfolio`, upload the contents of this folder to its root, and select Settings → Pages → Deploy from a branch → main → / (root). Test the resulting link in a private browser window before submitting on Moodle.

## Reproduction
Install the dependencies with `pip install -r requirements.txt`.

- **Housing:** `python code/housing.py` uses the included cleaned CSV and prints test metrics. The full original notebook is also included; its live scraping steps need internet access. The model reproduction does not require scraping.
- **TVMaze:** `python code/tvmaze.py` reads `code/tvmaze_shows_10k.csv` if present, otherwise collects a new snapshot through https://www.tvmaze.com/api. The original CSV is unavailable. A new collection can differ, and the complete API run has not been verified. The website's chart comes from the saved original notebook results, also provided as `code/tv_genre_snapshot.csv`.
- **SQL:** Get the official PostgreSQL dataset and setup scripts from https://lukeb.co/sql_project_csvs (linked by https://www.lukebarousse.com/sql). Restore the four tables `job_postings_fact`, `company_dim`, `skills_dim`, `skills_job_dim` following the course instructions. Set `DATABASE_URL` to your PostgreSQL connection string and run `python code/run_sql.py`. It exports the query results and a skill demand plot. The website chart uses the instructor's published reference for the same query, not a fresh execution. Source: https://github.com/lukebarousse/SQL_Project_Data_Job_Analysis. The flat dataset at https://huggingface.co/datasets/lukebarousse/data_jobs is a separate published representation, not a verified substitute for the relational database.

## Before publication
Check permission to redistribute the housing CSV and CV (contains personal contact details). If necessary, remove the local files and link to the original source instead. Check the live site and all external links. Review course-guided SQL work against the instructor's own-work rule; if the SQL was copied rather than independently written, replace this project with an original analysis.
