<p align="center">
  <img src="docs/images/hero.png" alt="Olist Data Pipeline: an end-to-end medallion pipeline on PostgreSQL and dbt" width="100%">
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.12-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python 3.12">
  <img src="https://img.shields.io/badge/PostgreSQL-18-4169E1?style=flat-square&logo=postgresql&logoColor=white" alt="PostgreSQL 18">
  <img src="https://img.shields.io/badge/dbt--core-1.12-FF694B?style=flat-square&logo=dbt&logoColor=white" alt="dbt-core 1.12">
  <img src="https://img.shields.io/badge/pandas-3.0-150458?style=flat-square&logo=pandas&logoColor=white" alt="pandas 3.0">
  <img src="https://img.shields.io/badge/dbt%20build-105%20pass%20%C2%B7%201%20warn%20%C2%B7%200%20error-2EA44F?style=flat-square" alt="dbt build: 105 pass, 1 warn, 0 error">
  <img src="https://img.shields.io/badge/pytest-6%20passed-2EA44F?style=flat-square&logo=pytest&logoColor=white" alt="pytest: 6 passed">
</p>

## The problem

[Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce), a Brazilian
e-commerce marketplace, tells customers to expect their order in about **24 days**.
It usually arrives in **12**. More than nine in ten orders beat the promise.

So why care about late deliveries at all? Because the few that miss the date
**wreck the reviews**. An order that arrives more than a week early averages 4.3 stars. One that arrives
more than a week late averages 1.7, and four in five of those customers give 1 or 2 stars.

<img src="docs/images/stakes.png" alt="Promised 24.4 days, delivered in 12.5; average review falls from 4.32 to 1.70 as delays grow" width="100%">

That turns a vague worry into one concrete question:

> ### Which orders, sellers, and regions are late most often?

## Building the evidence

The raw data is 9 CSV files with no types, duplicates, and odd timestamps. Before
answering anything, I built a pipeline I could trust: Python loads the files as-is
(**Bronze**), dbt cleans them (**Silver**), and dbt models them into a star schema with the
business rules (**Gold**).

<img src="docs/images/architecture.png" alt="Architecture: Kaggle source, Bronze, Silver, Gold, and analysis" width="100%">

Every table and every dependency, as dbt sees them:

<img src="docs/images/data-lineage.png" alt="Lineage of every Bronze table, Silver model, and Gold model" width="100%">

The Gold layer is a star schema with two facts: one row per order, and one row per item,
so multi-item orders are never counted twice.

<img src="docs/images/star-schema.png" alt="Star schema with fct_orders, fct_order_items, and four dimensions" width="100%">

An order is **late** when it reaches the customer after the estimated date, compared by
calendar day (`delay_days > 0`). Full definitions: [gold-design.md](docs/gold-design.md).

## What the data says

Overall, **6,535 of 96,476** orders that reached the customer were late: **6.8%**.
That average hides three stories.

### 1. Where: the Nordeste, and one state in particular

<img src="docs/images/findings.png" alt="Late rate by region, and three states with different rate and volume stories" width="100%">

The Nordeste is late **12.7%** of the time, more than twice the Sul (5.9%). But a high
rate is not the same as a big problem: Alagoas has the highest rate (21.4%) on only 397
orders, while São Paulo has the **most** late orders (1,820) at a low rate. **Rio de Janeiro
is high on both**, which makes it a good first place to look.

### 2. When: late deliveries come in waves

<img src="docs/images/when.png" alt="Monthly late rate with peaks in November 2017, February 2018, and March 2018" width="100%">

Most months sit below the average, then the rate jumps: **12.4%** in November 2017, the
busiest month in the data (7,544 orders), and **19.0%** in March 2018. The data shows
*when* this happened, not *why*.

### 3. Who: the seller, or the carrier?

<img src="docs/images/who.png" alt="Late rate by handover timing, and the top 10 sellers with their late-handover rate" width="100%">

When a seller hands the parcel to the carrier late, the order is late **20.8%** of the
time, against 5.4% when the handover is on time. Yet **72% of all late orders were handed
over on time**: most of the delay builds up after the parcel leaves the seller. Among the
worst sellers, both patterns exist. One hands over 73.8% of its orders late; another
hands over none late and is still late 20.9% of the time.

### And what does *not* matter much: the product

Among categories with at least 500 orders, even the worst one (office furniture) is late
only **8.1%** of the time, close to the 6.8% average. What is inside the box barely changes
whether it arrives on time.

> [!NOTE]
> These are associations, not proven causes. 2,965 orders never reached the customer and
> have no delivery date, so they are not counted as late; the real delivery problem may be
> larger than 6.8%. Every number above comes from a query in [`dbt/analyses/`](dbt/analyses).

## Why these numbers can be trusted

<img src="docs/images/data-quality.png" alt="Tests and checks at the Bronze, Silver, and Gold layers" width="100%">

I also **broke the pipeline on purpose**. Changing the late rule from `> 0` to `>= 0`
still built every table without a single error, but the business test caught
**1,292** wrongly flagged orders. That is exactly the number of orders that arrive on the
estimated day. Removing the "latest review per order" filter grew `fct_orders` from 99,441
to 99,992 rows, and the uniqueness and money-total tests both failed. Both exercises are
written up in the [error log](docs/error-log.md).

## Where I would look first

- **Rio de Janeiro and the Nordeste routes:** the highest volume of late orders sits in RJ,
  and the highest rates sit in the Nordeste.
- **Sellers with frequent late handovers:** for some top sellers, more than half of their
  orders leave late, which is something the seller can fix.
- **The peak months:** whatever happened in November 2017 and February–March 2018 is
  worth asking the operations team about.

## Key design decisions

- **Bronze keeps everything as text,** so pandas cannot guess types wrong (zip codes keep their leading zeros). [ADR 0001](docs/adr/0001-bronze-layer-design.md)
- **Silver removes only exact duplicates.** Odd timestamps and duplicate keys are flagged, not deleted, because dropping data is a business decision for Gold. [ADR 0002](docs/adr/0002-silver-layer-design.md)
- **Gold has two facts, per order and per item,** and reduces side tables to one row per order before joining (latest review, summed payments), to prevent fan-out. [ADR 0003](docs/adr/0003-gold-layer-design.md)
- **Rankings need at least 30 evaluable orders,** so a seller with 1 late order out of 1 does not top the list at 100%.

## Scope: what I deliberately left out

A tool is added only when the problem needs it as much as it needs Python, SQL, dbt, and PostgreSQL.

| Tool | Why not in this project |
|---|---|
| PySpark / Databricks | Would repeat the dbt transformations on a small dataset |
| S3 + Athena | Would only move results that PostgreSQL already answers |
| Airflow | Scheduling a static dataset would be practice only |
| Kafka | Streaming would be artificial (a replay of static files) |
| AWS / Terraform | Dropped together with the AWS stage |

<details>
<summary><b>Run it locally</b></summary>

<br>

Requires Python 3.12 and PostgreSQL 18. The dataset is public, so no Kaggle token is needed.
Commands are for PowerShell, run from the project root.

1. **Database (once).** As a PostgreSQL superuser, run `sql/00_setup.sql` after replacing
   `<PASSWORD>`. Lines 1–2 create the role `data_engineer` and the database
   `supply_chain_data_pipeline`; connect to that database, then run line 3 to create the
   `bronze` schema. For the `prod` target, also run `sql/01_prod_schemas.sql`.
2. **Environment.**
   ```powershell
   python -m venv .venv
   .venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```
3. **Credentials.** Copy `.env.example` to `.env` and fill in `DB_HOST`, `DB_PORT`,
   `DB_NAME`, `DB_USER`, and `DB_PASSWORD`.
4. **Bronze.**
   ```powershell
   python -m src.main
   python -m scripts.reconcile   # optional: compare CSV and table row counts
   ```
5. **Silver and Gold.**
   ```powershell
   cd dbt
   dotenv -f ..\.env run -- dbt deps
   dotenv -f ..\.env run -- dbt build --select tag:silver tag:gold                 # dev
   dotenv -f ..\.env run -- dbt build --select tag:silver tag:gold --target prod   # prod
   ```
6. **The story queries.** `dotenv -f ..\.env run -- dbt compile --select path:analyses`,
   then run the compiled SQL from `dbt/target/compiled/olist_pipeline/analyses/`.
7. **Unit tests** (from the project root): `python -m pytest -v`

</details>

<details>
<summary><b>Repository structure</b></summary>

<br>

```
olist-delivery-delay-pipeline/
├── src/              Bronze pipeline: config, logger, download, reader, loader, main
├── scripts/          reconcile.py: CSV vs. table row counts
├── tests/            pytest unit tests
├── sql/              database and schema setup
├── dbt/
│   ├── models/silver/olist/   9 staging models
│   ├── models/gold/           4 dims, 2 facts, 2 marts
│   ├── seeds/                 seed_state_region.csv
│   ├── analyses/              the 9 queries behind "What the data says"
│   ├── macros/                cleaning and schema-name macros
│   └── tests/                 custom data tests
└── docs/             design notes, ADRs, logs, images
```

</details>

## Documentation

| Document | What it covers |
|---|---|
| [ADR 0001](docs/adr/0001-bronze-layer-design.md) · [0002](docs/adr/0002-silver-layer-design.md) · [0003](docs/adr/0003-gold-layer-design.md) | Design decisions per layer |
| [silver-profiling.md](docs/silver-profiling.md) | Profiling of the raw data before cleaning |
| [silver-test-decisions.md](docs/silver-test-decisions.md) | Every Silver test that did not fully pass, and why |
| [gold-design.md](docs/gold-design.md) | Business definitions, grain, and detailed findings |
| [verification-log.md](docs/verification-log.md) | Bronze reconciliation, idempotency, and failure tests |
| [error-log.md](docs/error-log.md) | Real errors and deliberate failure exercises, with fixes |

<sub>The docs are written in Indonesian. Dataset: Brazilian E-Commerce Public Dataset by Olist, on Kaggle.</sub>
