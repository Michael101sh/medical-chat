# The data

## Papers

`articles.csv` has 10,000 papers from PubMed across four topics: glioblastoma, type 2 diabetes, heart failure and sepsis. They cover 1980 to 2026 and many kinds of papers: trials, reviews, guidelines, case reports, and more. One row per paper.

`docker compose up` loads them into MongoDB: database `medint`, collection `articles`, one document per paper. Every field is stored as it is in the CSV, as a string, except `year`, which is a number. Nothing else is set up for you.

| Field | What it is |
|---|---|
| `pmid` | The paper's PubMed ID. Unique. |
| `topic` | Which of the four topics we collected it under. |
| `title`, `abstract` | As published. Abstracts are in English. Structured abstracts have their section labels in capitals. |
| `journal`, `year` | Where and when it was published. |
| `pub_types` | PubMed's labels for what kind of paper it is, separated by `\|`. A paper can have several. |
| `mesh_terms` | Subject headings that PubMed's indexers assigned, separated by `\|`. A `*` marks a main topic of the paper. |
| `nct_ids` | ClinicalTrials.gov registry numbers, if the paper reports one. Mostly empty. |
| `doi` | The paper's DOI, if it has one. |
| `authors` | Author names as "Surname Initials", separated by `\|`. |
| `collective_name` | The group credited as author, such as a study group or committee, separated by `\|`. Empty for most papers. |
| `comments_corrections` | Links PubMed records between this paper and others: letters about it, errata, retractions. Format is `type:pmid`, separated by `\|`. |

The data comes straight from PubMed. It is not cleaned. Fields are missing, labels are sometimes wrong or confusing, and old records are thinner than new ones. The 10,000 papers are a sample we chose, not the whole field.

## Trials

The trials service answers `GET http://localhost:8090/trials?condition=<topic>`, where the topic is one of the four above. A successful response looks like this:

```json
{
  "condition": "sepsis",
  "count": 30,
  "trials": [
    {
      "nct_id": "NCT00000000",
      "topic": "sepsis",
      "title": "...",
      "status": "RECRUITING",
      "phases": ["PHASE3"],
      "conditions": ["Sepsis", "Septic Shock"],
      "interventions": ["..."],
      "countries": ["France", "Germany"],
      "enrollment": 1200,
      "start_date": "2024-03",
      "summary": "...",
      "url": "https://clinicaltrials.gov/study/NCT00000000"
    }
  ]
}
```

The trials are a snapshot from ClinicalTrials.gov. `GET /health` on the same service answers at once.
