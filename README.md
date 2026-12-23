# Medint Full Stack assessment

## Clinical Answer Assessment

### Time: 2.5 hours, then you present

### Overview

A clinician asks a treatment question and gets an answer built from the medical literature. Build that answer end to end: a React page, a FastAPI service, MongoDB and a Claude agent in the loop.

The answer is not one block of text. It is made of three parts that come from different places and are ready at different times. **Focus on making that answer work well for the end user.**

Achieve as much as you can, and prefer quality over quantity: one block that works well, that you checked, own and feel comfortable with, is worth more than three that half work. But also aim for the stars.

---

### How the session runs

| Part | Time | What happens |
|------|------|--------------|
| Kickoff | about 10 min | We walk through this file, give you your Claude API key, and answer questions |
| Your work | 2.5 hours | You build on your own machine, with your own tools |
| Presentation | about 30 min | You show what you built and explain your decisions, then we ask questions |


---

### AI Tool Usage

**You're encouraged to use an AI assistant** throughout this assessment. At the kickoff we give you a Claude API key. Use it both for your AI assistant and for the app you build.

#### Submit These 2 Things:
1. Working code
2. Your AI conversation history in `CONVERSATION_LOG.md` (or screenshots if you prefer it that way)

> We care about how you work with AI as much as the result. We will ask you about your choices so get ready!

---

### Requirements

#### Core: The Answer (Focus Here!)

The clinician types a question about one of four conditions: glioblastoma, type 2 diabetes, heart failure or sepsis. For example: *"My 58-year-old patient with anemia was just diagnosed with glioblastoma. Would adding temozolomide to radiotherapy help them live longer?"*

The answer has three blocks, **always shown in this order**:

1. **Bottom line** - a few sentences, what the studies are about and what they found.
2. **Studies** - the references: the papers the bottom line is based on, from the 10,000 papers in MongoDB.
3. **Clinical trials** - use trials that are recruiting now, you have the trials service in this repo for that.


The clinician asks between patients. They may wait for the answer, leave the page before it is complete, or come back the next day to a question they already asked.

**How the answer behaves in these situations is your decision**: what the clinician sees and when, what you store, and what happens when they return. 

#### The trials service

`services/trials` is a small service we wrote. It starts with `docker compose up` and answers at `GET http://localhost:8090/trials?condition=heart failure`.

Treat it as a service owned by another team: you can read its code, but you cannot change it.

#### If Time Permits

- Let the clinician narrow the studies by year or by type of study
- Let the clinician ask a second question or more, each building on the ones before

---

### What We Evaluate

| Focus | What we look at |
|-------|-----------------|
| Frontend | How you structure components and state, how the page behaves while an answer is being built, and general UX |
| Backend | Typed, readable Python and a clear API |
| Data | How you store what you need and how you query it |
| Working with AI | How you direct your tools and how you check what they give you |
| Quality | What you did to check your own work before you presented it |
| Communication | Whether you can explain what you built, why, and what you would do differently |

We prioritize **quality over quantity**: a small thing that works and that you can explain over a long list of features. This file does not spell everything out. Where it is silent, decide. In the presentation, tell us what you decided, what you left out and why.

---

### Tech Stack

**Required:**
- Frontend: React with TypeScript
- Backend: Python with FastAPI
- Database: MongoDB (provided)
- LLM: Claude, with the provided API key

Everything else is your choice: libraries, state management, styling, test tools, which Claude model you call. If this is not your usual stack, that is fine. You still need to be able to explain and defend what is in your code.

---

### Getting Started

#### 1. Before the session
Have these installed: Docker Desktop, Python 3.12 or newer, Node 22 or newer.

#### 2. Add your API key
```bash
cp .env.example .env
```
Paste the key we gave you into `.env`. The key has a **$50 limit** and stops working when the limit is reached. That limit covers both your AI assistant and your app, and the app needs to work in your presentation. We turn the key off after the presentation.

#### 3. Start MongoDB and the trials service
```bash
docker compose up -d
```

This starts:
- MongoDB at `localhost:27017`, database `medint`, collection `articles` (10,000 papers). The first start takes about a minute to load them.
- Mongo Express (DB admin UI) at `http://localhost:8081` (admin/admin)
- The trials service at `http://localhost:8090`

#### 4. Start the backend
```bash
cd backend
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```
`http://localhost:8000/api/health` should report 10,000 articles.

#### 5. Start the frontend
```bash
cd frontend
npm install
npm run dev
```
`http://localhost:5173` should show that the backend is connected.

See `data/README.md` for the fields of a paper and of a trial.

---

### What's Provided

```
├── README.md                # The task. Start here
├── CONVERSATION_LOG.md      # Your AI conversation history
├── .env.example             # Copy to .env, add your key
├── docker-compose.yml       # MongoDB, Mongo Express, data loader, trials service
├── data/
│   ├── README.md            # Field descriptions
│   └── articles.csv         # 10,000 PubMed papers
├── scripts/load_data.py     # Loads the papers into MongoDB
├── services/trials/         # The trials service. Do not change it
├── backend/                 # Empty FastAPI app: settings and a health check
└── frontend/                # Empty React + TypeScript app (Vite)
```

The backend and frontend are a starting point, not a design. Change or replace anything in them. You create the rest.

---

### Words You May Not Know

- **PMID**: the ID number of a paper in PubMed, the main database of medical papers.
- **Clinical trial**: a study where patients are given a treatment and followed. A **recruiting** trial is still accepting patients.
- **NCT number**: the registration ID of a trial on ClinicalTrials.gov, the public trial registry.

You don't need more medicine than this. If a clinical question comes up, make a reasonable assumption and tell us about it in the presentation.

---

### Tips

- Read real rows of the data before you design anything. It comes straight from PubMed and is not cleaned
- Watch your Claude API spend. Decide how much text Claude really needs to read

---

### Questions?

We are available for you, feel free to call anytime.

---

## Resetting the database

To wipe the database and load the papers again:

```bash
docker compose down -v && docker compose up -d
```
