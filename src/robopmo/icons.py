"""Utilities for copying table icons between organizations."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Tuple

from data_discovery import DataDiscovery
from data_model import DataModel, Table
from doss_api import DossAPI


@dataclass
class IconUpdate:
    table_name: str
    source_table_id: str
    target_table_id: str
    source_icon_id: Optional[str]
    previous_icon_id: Optional[str]
    changed: bool


@dataclass
class IconCopySummary:
    source_org_id: str
    target_org_id: str
    updates: List[IconUpdate] = field(default_factory=list)
    unchanged: List[IconUpdate] = field(default_factory=list)
    missing_matches: List[str] = field(default_factory=list)
    ambiguous_matches: List[str] = field(default_factory=list)
    missing_icons: List[str] = field(default_factory=list)


def copy_icons_between_orgs(
    api: DossAPI,
    source_org_id: str,
    target_org_id: str,
    *,
    dry_run: bool = False,
) -> IconCopySummary:
    discovery = DataDiscovery(api)
    source_model = discovery.build_complete_data_model(source_org_id)
    target_model = discovery.build_complete_data_model(target_org_id)

    icons_payload = api.fetch_all_icons()
    source_icon_map, target_icon_map = _build_icon_maps(icons_payload, source_org_id, target_org_id)

    summary = IconCopySummary(source_org_id=source_org_id, target_org_id=target_org_id)

    source_index = _TableIndex.build(source_model)
    target_index = _TableIndex.build(target_model)

    seen_targets: set[str] = set()

    for table in source_model.tables.values():
        if table.id not in source_icon_map:
            summary.missing_icons.append(table.name or table.id)
            continue

        match, reason = target_index.find_match(table)
        if not match:
            if reason == "ambiguous":
                summary.ambiguous_matches.append(table.name or table.id)
            else:
                summary.missing_matches.append(table.name or table.id)
            continue

        if match.id in seen_targets:
            summary.ambiguous_matches.append(table.name or table.id)
            continue

        seen_targets.add(match.id)

        source_icon_id = source_icon_map.get(table.id)
        target_icon_id = target_icon_map.get(match.id)

        update = IconUpdate(
            table_name=table.name,
            source_table_id=table.id,
            target_table_id=match.id,
            source_icon_id=source_icon_id,
            previous_icon_id=target_icon_id,
            changed=bool(source_icon_id and source_icon_id != target_icon_id),
        )

        if update.changed:
            summary.updates.append(update)
            if not dry_run and source_icon_id:
                api.update_table_icon(match.id, source_icon_id)
        else:
            summary.unchanged.append(update)

    return summary


class _TableIndex:
    def __init__(self, by_name: Dict[str, List[Table]], by_slug: Dict[str, List[Table]]):
        self.by_name = by_name
        self.by_slug = by_slug

    @staticmethod
    def build(model: DataModel) -> "_TableIndex":
        by_name: Dict[str, List[Table]] = {}
        by_slug: Dict[str, List[Table]] = {}

        for table in model.tables.values():
            name_key = _normalize(table.name)
            if name_key:
                by_name.setdefault(name_key, []).append(table)

            slug_key = _normalize(table.slug)
            if slug_key:
                by_slug.setdefault(slug_key, []).append(table)

        return _TableIndex(by_name, by_slug)

    def find_match(self, table: Table) -> Tuple[Optional[Table], str]:
        name_key = _normalize(table.name)
        slug_key = _normalize(table.slug)

        if name_key:
            candidates = self.by_name.get(name_key, [])
            match = _select_candidate(candidates, slug_key)
            if isinstance(match, Table):
                return match, "matched"
            if match == "ambiguous":
                return None, "ambiguous"

        if slug_key:
            candidates = self.by_slug.get(slug_key, [])
            match = _select_candidate(candidates, slug_key=None)
            if isinstance(match, Table):
                return match, "matched"
            if match == "ambiguous":
                return None, "ambiguous"

        return None, "missing"


def _select_candidate(candidates: List[Table], slug_key: Optional[str]) -> Table | str | None:
    if not candidates:
        return None
    if len(candidates) == 1:
        return candidates[0]
    if slug_key:
        filtered = [tbl for tbl in candidates if _normalize(tbl.slug) == slug_key]
        if len(filtered) == 1:
            return filtered[0]
    return "ambiguous"


def _normalize(value: Optional[str]) -> Optional[str]:
    if not value:
        return None
    return value.strip().lower()


def _build_icon_maps(payload: Dict[str, Any], source_org_id: str, target_org_id: str) -> Tuple[Dict[str, str], Dict[str, str]]:
    icons = payload.get("data", {}).get("icons", []) if isinstance(payload, dict) else []
    source_map: Dict[str, str] = {}
    target_map: Dict[str, str] = {}

    for icon in icons:
        icon_id = icon.get("id")
        tables = icon.get("tables", [])
        if not icon_id or not isinstance(tables, list):
            continue
        for table in tables:
            org = (table.get("organization") or {}).get("id") if isinstance(table, dict) else None
            table_id = table.get("id") if isinstance(table, dict) else None
            if not org or not table_id:
                continue
            if org == source_org_id:
                source_map[table_id] = icon_id
            elif org == target_org_id:
                target_map[table_id] = icon_id

    return source_map, target_map
