"""Organization data retrieval commands."""

from __future__ import annotations

from datetime import datetime
from pathlib import Path

from csv_generator import CSVGenerator
from data_discovery import DataDiscovery
from doss_api import DossAPI
from enum_extractor import EnumExtractor

from .. import utils


def register(subparsers) -> None:
    retrieve_parser = subparsers.add_parser(
        "retrieve-org",
        help="Extract an organization's schema, reference CSV, and starter visuals",
    )
    retrieve_parser.add_argument("org_id", help="Organization ID to extract")
    retrieve_parser.add_argument(
        "--output-dir",
        type=Path,
        help="Optional directory to create the extracted folder inside",
    )
    retrieve_parser.set_defaults(handler=_run_full_extract)

    schema_parser = subparsers.add_parser(
        "retrieve-org-schema",
        help="Fetch only schema assets for dummy-data workflows",
    )
    schema_parser.add_argument("org_id", help="Organization ID to extract")
    schema_parser.add_argument(
        "--output-dir",
        type=Path,
        help="Optional directory to create the extracted folder inside",
    )
    schema_parser.set_defaults(handler=_run_schema_only)


def _build_data_model(org_id: str):
    api_client = DossAPI()
    discovery = DataDiscovery(api_client)
    return discovery.build_complete_data_model(org_id)


def _prepare_destination(data_model, root: Path | None) -> Path:
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    org_name = data_model.organization_name or data_model.organization_id
    base_name = f"{utils.sanitize_filename(org_name)}_{timestamp}"
    parent = root or Path.cwd()
    destination = parent / base_name
    destination.mkdir(parents=True, exist_ok=False)
    return destination


def _write_common_assets(data_model, destination: Path) -> None:
    reference_csv = destination / "Tables_and_Fields_Reference.csv"
    utils.write_reference_csv(data_model, reference_csv)

    data_model_root = destination / "data_model"
    data_model_root.mkdir(parents=True, exist_ok=True)
    utils.write_complete_model_json(data_model, data_model_root / "complete_data_model.json")
    utils.dump_schemas(data_model, data_model_root / "schemas")

    enum_extractor = EnumExtractor(data_model)
    if enum_extractor.extract_from_data_model(data_model):
        utils.write_enum_analysis(enum_extractor, data_model_root / "enum_analysis")

    summary = CSVGenerator.generate_summary_report(data_model)
    (data_model_root / "summary_report.txt").write_text(summary, encoding="utf-8")


def _run_full_extract(args) -> int:
    data_model = _build_data_model(args.org_id)
    destination = _prepare_destination(data_model, args.output_dir)

    _write_common_assets(data_model, destination)
    utils.write_visualizations(data_model, destination / "visualizations")
    print(f"Extraction complete: {destination}")
    return 0


def _run_schema_only(args) -> int:
    data_model = _build_data_model(args.org_id)
    destination = _prepare_destination(data_model, args.output_dir)

    _write_common_assets(data_model, destination)
    print(f"Schema assets written to: {destination}")
    return 0
