from __future__ import annotations

from pathlib import Path

from src.common.project_paths import resolve_project_path


def read_text(path: str) -> str:
    return Path(resolve_project_path(path)).read_text(encoding="utf-8")


def test_pipeline_doc_reflects_trigger_only_landing_flow() -> None:
    pipeline_doc = read_text("docs/reference/pipeline.md")

    assert "Landing -> Silver -> Gold -> BI Export" in pipeline_doc
    assert "Physical copy to `raw`: removed from the current design" in pipeline_doc
    assert "Bronze -> raw ingestion" not in pipeline_doc
    assert "raw.csv" not in pipeline_doc
    assert "ingestion_year" not in pipeline_doc
    assert "ingestion_month" not in pipeline_doc


def test_overview_doc_matches_current_pipeline_shape() -> None:
    overview_doc = read_text("docs/architecture/overview.md")

    assert "Landing -> Silver -> Gold -> BI Export" in overview_doc
    assert "landing_to_bronze" not in overview_doc
    assert "reads the CSV from the exact `landing` object" in overview_doc
    assert "event-driven ingestion from `landing`" in overview_doc
    assert "gold_to_bi_export" in overview_doc


def test_implementation_doc_describes_current_validation_status() -> None:
    implementation_doc = read_text("docs/reference/implementation.md")

    assert "Landing -> Silver -> Gold -> BI Export -> Validate Catalog" in implementation_doc
    assert "validated functionally end to end" in implementation_doc
    assert "code only, not validated in AWS" not in implementation_doc
    assert "AWS execution has not been validated yet" not in implementation_doc


def test_docs_describe_local_bi_snapshot_and_future_live_connectors() -> None:
    terraform_usage = read_text("docs/operations/terraform-usage.md")
    overview_doc = read_text("docs/architecture/overview.md")

    assert "`bi/hr_attrition_snapshot/hr_attrition_snapshot.csv`" in terraform_usage
    assert "local BI consumption path" in terraform_usage
    assert "QuickSight, Athena drivers, and other live BI connectors are documented as future features" in terraform_usage
    assert "local BI snapshot export" in overview_doc
    assert "Future features" in overview_doc
