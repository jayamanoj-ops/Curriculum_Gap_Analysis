# scrape_jobs_and_extract_skills.py
import requests, time, re, csv
from bs4 import BeautifulSoup
from collections import Counter
from urllib.parse import urlencode

# minimal skill list to search for; you can expand
SKILLS = ["python","sql","tensorflow","pytorch","docker","kubernetes","aws","gcp","azure",
          "spark","airflow","dbt","mlops","llm","prompt","tableau","powerbi","git","ci/cd","dbt","data engineering"]

HEADERS = {"User-Agent":"Mozilla/5.0 (compatible; CurriculumGapBot/1.0; +your-email@example.com)"}

def indeed_search(q, location="Bengaluru"):
    params = {"q": q, "l": location}
    url = "https://www.indeed.co.in/jobs?" + urlencode(params)
    r = requests.get(url, headers=HEADERS, timeout=15)
    r.raise_for_status()
    return r.text

def parse_indeed_page(html):
    soup = BeautifulSoup(html, "html.parser")
    snippets = []
    # Indeed often includes job snippets in <div class="jobsearch-SerpJobCard"> or similar
    for div in soup.select("div.job_seen_beacon, div.cardOutline, div.jobsearch-SerpJobCard"):
        text = div.get_text(" ", strip=True)
        if text:
            snippets.append(text.lower())
    return snippets

def naukri_search(q):
    params = {"k": q, "l": "Bengaluru"}
    url = "https://www.naukri.com/"  # search endpoint is dynamic; use site search fallback
    # Simpler: use general search via query url (naukri blocks heavy scraping, treat carefully)
    # For robust scraping use their API or licensed data feed.
    return []

def count_skills(snippets, skills=SKILLS):
    c = Counter()
    for s in snippets:
        for skill in skills:
            # simple word match
            pattern = r"\b" + re.escape(skill.lower()) + r"\b"
            if re.search(pattern, s):
                c[skill] += 1
    return c

if __name__ == "__main__":
    all_snips = []
    queries = ["data engineer", "machine learning engineer", "data scientist", "software engineer", "mlops engineer"]
    for q in queries:
        try:
            html = indeed_search(q)
            snips = parse_indeed_page(html)
            all_snips.extend(snips)
            time.sleep(2)  # be polite
        except Exception as e:
            print("Indeed failed for", q, e)
    # optionally extend to more pages: follow pagination links and sleep
    counts = count_skills(all_snips)
    # Save counts to CSV
    with open("data/job_skill_counts.csv","w",newline="",encoding="utf8") as f:
        writer = csv.writer(f)
        writer.writerow(["skill","count"])
        for k,v in counts.most_common():
            writer.writerow([k,v])
    print("Saved job skill counts to data/job_skill_counts.csv")
