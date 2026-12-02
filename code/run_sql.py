from pathlib import Path
import os
import pandas as pd
import psycopg
import matplotlib.pyplot as plt
base = Path(__file__).resolve().parent
with psycopg.connect(os.environ['DATABASE_URL']) as conn:
    with conn.cursor() as cur:
        cur.execute('SELECT COUNT(*) FROM job_postings_fact')
        print('Job postings:',cur.fetchone()[0])
        for path in sorted((base / 'sql').glob('*.sql')):
            cur.execute(path.read_text())
            result=pd.DataFrame(cur.fetchall(),columns=[col.name for col in cur.description])
            print(path.name, result.to_string(index=False))
            result.to_csv(base / (path.stem+'.csv'), index=False)
            if path.name.startswith('3_'):
                ax=result.plot.barh(x='skills',y='demand_count',legend=False)
                ax.set_xlabel('Number of remote Data Analyst postings'); ax.set_ylabel('Skill')
                ax.set_title('Most requested skills'); ax.invert_yaxis()
                plt.tight_layout(); plt.savefig(base.parent/'assets'/'sql-results.png',dpi=170)
