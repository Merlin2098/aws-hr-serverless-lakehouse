# HR Attrition Lakehouse on AWS

**Drop an HR spreadsheet export into S3 and get back a validated, analysis-ready dataset that shows where a company is losing people.**

Employee data often lives in CSV exports that someone cleans by hand before every report. This project automates that work: each new file is checked, standardized, and published as a table that HR and People Analytics teams can open in Tableau or query with SQL.

![Tableau dashboard showing attrition by department, overtime, salary band, and role](./docs/architecture/assets/dashboard.png)

*Tableau dashboard built on the file this pipeline produces.*

## What the data shows

Results from the sample dataset, which covers 1,470 employees:

| Business question | Answer |
| --- | --- |
| How many people are leaving? | 237 employees, or **16.1%** |
| Is overtime related to attrition? | **30.5%** of employees who work overtime left, compared with **10.4%** of those who don't |
| Which role has the highest attrition? | Sales representatives, at **39.8%** (83 employees) |
| Which department has the highest attrition? | Sales, at **20.6%**. Research & development has the lowest, at 13.8% |

An HR team could use this to decide where to look first, such as overtime policy or sales representative retention. The figures show associations, not causes.

The data is the public [IBM HR Analytics Employee Attrition & Performance](https://www.kaggle.com/datasets/pavansubhasht/ibm-hr-analytics-attrition-dataset) dataset. It is fictional and contains no real employees.

## What goes in and what comes out

| | Input | Output |
| --- | --- | --- |
| **Format** | Raw CSV with 35 columns | CSV snapshot for BI, plus partitioned Parquet for SQL |
| **Department** | `Sales` | `sales` |
| **Overtime** | `Yes` | `true` |
| **Job satisfaction** | `4` | `4` and `very_high` |
| **Traceability** | None | Source file, run ID, and processing time on every row |

The run stops if the data breaks its [contract](./src/configs/contracts.yaml): duplicate employees, missing required values, or values outside the allowed range. Bad data fails visibly instead of reaching the dashboard.

## How it works

```mermaid
flowchart LR
    A[CSV uploaded to S3] --> B[Clean and standardize<br/>Silver]
    B --> C[Model for analysis<br/>Gold]
    C --> D[Export CSV snapshot]
    D --> E[Validate with Athena]
    D -.-> F[Tableau]
```

1. Uploading a CSV to S3 triggers the pipeline through EventBridge.
2. Step Functions runs three AWS Glue jobs in order: `bronze_to_silver`, `silver_to_gold`, and `gold_to_bi_export`.
3. Athena checks that the final table can be queried.
4. You download the snapshot and open it in Tableau or another BI tool.

CloudWatch and SNS handle alerts, and AWS Budgets tracks spend. Terraform creates all of the infrastructure.

<details>
<summary>Full AWS architecture diagram</summary>

![AWS architecture diagram](./docs/architecture/assets/data-lakehouse-architecture.png)

</details>

## Try it locally

You don't need an AWS account. The same SQL runs on your machine with DuckDB.

1. Install the dependencies:

   ```bash
   python -m venv .venv
   source .venv/bin/activate   # Windows: .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```

2. Download the [dataset from Kaggle](https://www.kaggle.com/datasets/pavansubhasht/ibm-hr-analytics-attrition-dataset) and save the CSV as `data/input/hr_attrition.csv`. It is not included in this repository because of its size and license.

3. Run the pipeline:

   ```bash
   python src/glue/run_local_pipeline.py
   ```

The result is written to `data/output/bi/hr_attrition_snapshot.csv`.

## Deploy to AWS

You need Terraform 1.5 or later and an AWS account. Deploying creates billable resources.

1. Copy the credentials template and add your access key:

   ```bash
   cp infra/env/.env.example infra/env/.env
   ```

   Git ignores `.env`. If you already use an AWS CLI profile, set `AWS_PROFILE` and skip to step 3.

2. Load the credentials into your terminal session. Terraform does not read `.env` by itself.

   ```bash
   set -a; source infra/env/.env; set +a
   ```

   For PowerShell, see [Terraform usage](./docs/operations/terraform-usage.md#access-keys-in-env).

3. Review and deploy:

   ```bash
   terraform -chdir=infra init
   terraform -chdir=infra plan -var-file="env/dev.tfvars"
   terraform -chdir=infra apply -var-file="env/dev.tfvars"
   ```

4. Remove everything when you finish:

   ```bash
   terraform -chdir=infra destroy -var-file="env/dev.tfvars"
   ```

   **This also deletes the S3 buckets and all data in them.**

## Project structure

| Path | Contents |
| --- | --- |
| [`src/`](./src) | Glue jobs, SQL transformations, and data contracts |
| [`infra/`](./infra) | All Terraform code, environment settings, and the credentials template |
| [`tests/`](./tests) | Automated tests |
| [`docs/`](./docs/README.md) | Architecture, operations guide, and [design decisions](./docs/adr) |

## Current limits

- This is a demo project, not a production HR system.
- Each snapshot covers one processing date and replaces the previous one.
- Tableau reads a downloaded file. There is no live connection to AWS.
- Terraform state is stored locally, so the setup suits one person rather than a team.
