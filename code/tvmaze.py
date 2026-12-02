from pathlib import Path
import os
os.chdir(Path(__file__).resolve().parent)


import time
import requests
import pandas as pd

BASE_URL = "https://api.tvmaze.com/shows"
EPISODES_URL_TEMPLATE = "https://api.tvmaze.com/shows/{id}/episodes"

TARGET_ROWS = 10000      # how many shows we want (at least)
MAX_PAGES = 200          # safety limit for pages
OUTPUT_CSV = "tvmaze_shows_10k.csv"

# Headers help some websites treat us like a normal browser
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                  "AppleWebKit/537.36 (KHTML, like Gecko) "
                  "Chrome/120.0 Safari/537.36"
}


def fetch_shows_page(page: int):
    """
    Fetch one page of shows from TVMaze API.
    Returns a Python list with JSON objects.
    """
    params = {"page": page}
    resp = requests.get(BASE_URL, params=params, headers=HEADERS, timeout=20)

    # 404 means: no more pages
    if resp.status_code == 404:
        return []

    resp.raise_for_status()
    return resp.json()


def fetch_episode_count(show_id: int):
    """
    Returns number of episodes for a show (by its TVMaze id).
    If something goes wrong, returns None.
    """
    try:
        url = EPISODES_URL_TEMPLATE.format(id=show_id)
        resp = requests.get(url, headers=HEADERS, timeout=20)

        if resp.status_code == 404:
            return None

        resp.raise_for_status()
        episodes = resp.json()
        return len(episodes)
    except Exception:
        return None


def normalize_show(show: dict) -> dict:
    """
    Convert raw JSON from API into a flat dictionary with basic fields.
    We keep tvmaze_id for internal use, and later we will create our own id.
    """
    genres_list = show.get("genres") or []
    genres_str = ", ".join(genres_list) if genres_list else None

    rating = None
    rating_info = show.get("rating")
    if isinstance(rating_info, dict):
        rating = rating_info.get("average")

    return {
        "tvmaze_id": show.get("id"),    # original TVMaze id
        "name": show.get("name"),
        "language": show.get("language"),
        "genres": genres_str,
        "runtime": show.get("runtime"),
        "rating": rating,
        "weight": show.get("weight"),
        "episode_count": None,          # we will fill this later
    }

def main():
    all_shows = []
    page = 0

    print(f"Starting parsing TVMaze, goal: at least {TARGET_ROWS} shows.\n")

    # 3.1. Collect base info from pages
    while len(all_shows) < TARGET_ROWS and page <= MAX_PAGES:
        try:
            shows_raw = fetch_shows_page(page)
        except Exception as e:
            print(f"[ERROR] during request of page {page}: {e}")
            break

        # No data on this page then stop
        if not shows_raw:
            print(f"No more data on page {page}. Stopping.")
            break

        # Normalize each show JSON to a flat dict
        normalized = [normalize_show(s) for s in shows_raw]
        all_shows.extend(normalized)

        print(f"Page {page} processed. Total shows collected: {len(all_shows)}")

        page += 1
        time.sleep(0.3)  # small pause to be polite to the API

    if not all_shows:
        print("\nFailed to collect any shows. Check your connection.")
        return

    # 3.2. Convert to DataFrame
    df = pd.DataFrame(all_shows)
    print("\nRaw dataset shape (with possible duplicates):", df.shape)

    # 3.3. Remove duplicates by tvmaze_id
    df = df.drop_duplicates(subset=["tvmaze_id"]).reset_index(drop=True)
    print("After dropping duplicates by tvmaze_id:", df.shape)

    # 3.4. Fetch episode_count for each show
    print("\nFetching episode count for each show (this may take some time)...\n")

    episode_counts = []
    total = df.shape[0]

    for idx, tvmaze_id in enumerate(df["tvmaze_id"], start=1):
        cnt = fetch_episode_count(tvmaze_id)
        episode_counts.append(cnt)

        if idx % 100 == 0:
            print(f"{idx}/{total} shows processed...")
        time.sleep(0.2)  # prevent spamming the API too hard

    df["episode_count"] = episode_counts

    # 3.5. Create our own id starting from 1001 (1001, 1002, 1003, ...)
    df["id"] = range(1001, 1001 + len(df))

    # 3.6. Keep only final 8 columns in the required order
    df = df[["id", "name", "language", "genres",
             "runtime", "rating", "weight", "episode_count"]]

    # 3.7. Display sample and dataset size
    pd.set_option("display.max_columns", None)
    pd.set_option("display.width", 2000)

    print("\nData sample (first 10 rows):")
    print(df.head(10))

    print(f"\nFinal dataset size: {df.shape[0]} rows, {df.shape[1]} columns")

    # 3.8. Save to CSV
    df.to_csv(OUTPUT_CSV, index=False, encoding="utf-8-sig")
    print(f"\nData saved to file: {OUTPUT_CSV}")

if not Path(OUTPUT_CSV).exists():
    main()

import pandas as pd
import numpy as np

# Automatically get the uploaded file name
INPUT_CSV = "tvmaze_shows_10k.csv"
OUTPUT_CSV_CLEAN = "tvmaze_shows_clean.csv"

# Load the dataset
df = pd.read_csv(INPUT_CSV)

# Reassign IDs starting from 1001 to match Part 1
df["id"] = range(1001, 1001 + len(df))

print("Raw dataset shape:", df.shape)

print("\n=== df.head() ===")
print(df.head())

print("\n=== df.info() ===")
print(df.info())

print("\n=== df.describe() (numeric) ===")
print(df.describe())

print("\n=== df.describe(include='object') (categorical) ===")
print(df.describe(include='object'))

print("\n=== Missing values per column ===")
print(df.isna().sum())

print("\n=== Number of duplicated rows ===")
print(df.duplicated().sum())

print("\n=== Detecting wrong types (columns that should be numeric) ===")
expected_numeric = ["runtime", "rating", "weight", "episode_count"]
wrong_types = []

for col in expected_numeric:
    if col in df.columns and df[col].dtype == "object":
        wrong_types.append(col)

if wrong_types:
    print("Columns with wrong type:", wrong_types)
else:
    print("No wrong types detected.")


# Some numeric columns may have been loaded as object (string) because of missing values.
# We convert them to proper numeric format so we can analyze them correctly.
numeric_cols = ["id", "runtime", "rating", "weight", "episode_count"]

for col in numeric_cols:
    if col in df.columns:
        df[col] = pd.to_numeric(df[col], errors="coerce")  # convert safely

print("Data types after numeric conversion:")
print(df.dtypes)

# Clean text fields:
# - remove extra spaces
# - convert invalid strings such as "nan", "none", "" into real NaN
text_cols = ["name", "language", "genres"]

for col in text_cols:
    if col in df.columns:
        df[col] = df[col].astype(str).str.strip()
        df.loc[df[col].str.lower().isin(["nan", "none", "null", ""]), col] = np.nan

print("\nCleaned text column sample:")
print(df[["name", "language", "genres"]].head())

# Remove fully duplicated rows to ensure data consistency
before_rows = df.shape[0]
df = df.drop_duplicates().reset_index(drop=True)
after_rows = df.shape[0]
print(f"Removed duplicated rows: {before_rows - after_rows}")

# Fill missing numeric values with the median
for col in ["runtime", "rating", "weight", "episode_count"]:
    if col in df.columns:
        median_val = df[col].median()
        df[col] = df[col].fillna(median_val)
        print(f"Filled missing values in '{col}' with median = {median_val}")

# Fill missing text fields with a neutral placeholder
for col in ["name", "language", "genres"]:
    if col in df.columns:
        df[col] = df[col].fillna("Unknown")

print("\nMissing values after filling:")
print(df.isna().sum())

before_rows = df.shape[0]

# Ratings outside 0–10 do not make sense, remove them
df = df[(df["rating"] >= 0) & (df["rating"] <= 10)]

# Runtime above 300 minutes is unrealistic for TV episodes
df = df[(df["runtime"] >= 0) & (df["runtime"] <= 300)]

after_rows = df.shape[0]

print(f"Removed outliers: {before_rows - after_rows}")

print("\nNumeric summary after outlier removal:")
print(df[["runtime", "rating", "weight", "episode_count"]].describe())

# 1. Main genre (first genre in the list)
def get_main_genre(genres_str):
    if genres_str == "Unknown":
        return "Unknown"
    parts = [g.strip() for g in genres_str.split(",") if g.strip()]
    return parts[0] if parts else "Unknown"

df["main_genre"] = df["genres"].apply(get_main_genre)

# 2. Flag for multi-genre shows
def has_multiple(genres_str):
    if genres_str == "Unknown":
        return False
    parts = [g for g in genres_str.split(",") if g.strip()]
    return len(parts) > 1

df["is_multi_genre"] = df["genres"].apply(has_multiple)

# 3. Rating category (High, Medium, Low)
def rating_category(r):
    if r >= 8:
        return "High (>=8)"
    elif r >= 6:
        return "Medium (6-8)"
    else:
        return "Low (<6)"

df["rating_category"] = df["rating"].apply(rating_category)

print("\nSample of new derived columns:")
print(df[["name", "rating", "main_genre", "is_multi_genre", "rating_category"]].head())

print("\nFinal dataset shape:", df.shape)

print("\nFinal df.info():")
print(df.info())

print("\nFinal describe():")
print(df.describe())

# Save cleaned dataset for Part 3 (EDA)
df.to_csv(OUTPUT_CSV_CLEAN, index=False, encoding="utf-8-sig")
print(f"\nClean dataset saved as: {OUTPUT_CSV_CLEAN}")

import pandas as pd
import matplotlib.pyplot as plt

df = pd.read_csv("tvmaze_shows_clean.csv")

print("Clean dataset shape:", df.shape)

# Basic statistical overview
print("\n=== df.describe() (numeric) ===")
print(df[["rating", "runtime", "weight", "episode_count"]].describe())

print("\n=== df.describe(include='object') ===")
print(df[["name", "language", "genres", "main_genre", "rating_category"]].describe())

plt.figure(figsize=(6,4))
df["rating"].hist(bins=20)
plt.title("Distribution of Show Ratings")
plt.xlabel("Rating")
plt.ylabel("Number of Shows")
plt.show()

plt.figure(figsize=(6,4))
df["runtime"].hist(bins=20)
plt.title("Distribution of Episode Runtime")
plt.xlabel("Runtime (minutes)")
plt.ylabel("Count")
plt.show()

# Plot 3: Top 10 Main Genres

plt.figure(figsize=(8,4))
df["main_genre"].value_counts().head(10).plot(kind="bar")
plt.title("Top 10 Main Genres")
plt.xlabel("Genre")
plt.ylabel("Count")
plt.xticks(rotation=45)
plt.show()

# Plot 4: Average Rating by Main Genre
plt.figure(figsize=(12, 6))

df.groupby("main_genre")["rating"].mean().sort_values(ascending=False).plot(
    kind="bar",
    color="skyblue"
)

plt.title("Average Rating by Main Genre", fontsize=14)
plt.ylabel("Average Rating", fontsize=12)
plt.xlabel("Main Genre", fontsize=12)

plt.xticks(rotation=45, ha="right", fontsize=10)
plt.tight_layout()
plt.show()


# Plot 5: Relationship Between Runtime and Rating

plt.figure(figsize=(6,4))
plt.scatter(df["runtime"], df["rating"], alpha=0.4)
plt.title("Rating vs Runtime")
plt.xlabel("Runtime (minutes)")
plt.ylabel("Rating")
plt.show()



# Plot 6: Rating vs Episode Count

df_filtered = df[df["episode_count"] <= 300]   # filter shows with ≤ 300 episodes

plt.figure(figsize=(6,4))
plt.scatter(df_filtered["episode_count"], df_filtered["rating"], alpha=0.4)
plt.title("Rating vs Episode Count (Filtered ≤ 300)")
plt.xlabel("Episode Count")
plt.ylabel("Rating")
plt.show()

# After removing extreme outliers (shows with more than 300 episodes)
# the scatterplot becomes much clearer.
# Ratings still do not show any strong trend related to episode count.
# Most shows, regardless of having 10, 50, or 200 episodes, fall between ratings 6 and 8.
# This confirms that episode count does not determine show ratings.”

print(df["main_genre"].value_counts().head(5))

print(df[["runtime", "rating"]].corr())

print(df[["episode_count", "rating"]].corr())

print(df["rating_category"].value_counts())