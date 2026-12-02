from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass
class RepositorySpec:
    id: str
    repository: str
    commit: str
    history_enabled: bool = False
    history_commits: int = 0

    @classmethod
    def from_dict(cls, value: dict[str, Any]) -> "RepositorySpec":
        return cls(**value)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class FeatureTransaction:
    repository_id: str
    path: str
    scope: str
    kind: str
    name: str
    lineno: int
    features: set[str] = field(default_factory=set)
    feature_lines: dict[str, int] = field(default_factory=dict)

    @property
    def key(self) -> tuple[str, str, str, int]:
        return self.path, self.kind, self.name, self.lineno

    def add_feature(self, feature: str, line: int) -> None:
        self.features.add(feature)
        self.feature_lines.setdefault(feature, line)

    def to_dict(self) -> dict[str, Any]:
        value = asdict(self)
        value["features"] = sorted(self.features)
        return value


@dataclass
class Rule:
    rule_id: str
    repository_id: str
    repository: str
    commit: str
    scope: str
    entity_kind: str
    name_token: str | None
    requires: list[str]
    consequent: str
    category: str
    support_count: int
    applicable_count: int
    confidence: float
    global_confidence: float
    lift: float
    validation_support_count: int
    validation_applicable_count: int
    validation_confidence: float | None
    validation_wilson_lower_bound: float = 0.0
    generalization_stability: float | None = None
    project_support_count: int = 0
    project_applicable_count: int = 0
    project_confidence: float | None = None
    other_project_support_count: int = 0
    other_project_applicable_count: int = 0
    other_project_confidence: float | None = None
    project_specificity: float | None = None
    history_additions: int = 0
    history_removals: int = 0
    history_commits: int = 0
    history_stability: float | None = None
    score: float = 0.0
    rule_en: str = ""
    rule_zh: str = ""
    evidence: list[dict[str, Any]] = field(default_factory=list)
    history_evidence: list[dict[str, Any]] = field(default_factory=list)
    absorbed_rules: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, value: dict[str, Any]) -> "Rule":
        return cls(**value)


@dataclass
class BadPattern:
    pattern_id: str
    pattern_type: str
    repository_id: str
    repository: str
    commit: str
    scope: str
    entity_kind: str
    name_token: str | None
    requires: list[str]
    feature: str
    category: str
    source_rule_id: str | None
    suggested_action: str
    train_bad_count: int
    train_context_count: int
    train_bad_rate: float
    validation_bad_count: int
    validation_context_count: int
    validation_bad_rate: float | None
    quality_lower_bound: float
    history_corrections: int
    history_introductions: int
    history_commits: int
    history_correction_confidence: float | None
    history_wilson_lower_bound: float
    score: float
    severity: str
    pattern_en: str
    pattern_zh: str
    evidence: list[dict[str, Any]] = field(default_factory=list)
    history_evidence: list[dict[str, Any]] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, value: dict[str, Any]) -> "BadPattern":
        return cls(**value)


@dataclass
class HistoryEvent:
    repository_id: str
    commit: str
    parent: str
    path: str
    direction: str
    kind: str
    name: str
    scope: str
    feature: str
    entity_existed: bool
    split: str
    line: int
    entity_occurrence: int = 0

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class Finding:
    rule_id: str
    severity: str
    path: str
    line: int
    entity_kind: str
    entity_name: str
    message: str
    rule: str
    confidence: float
    evidence: list[dict[str, Any]]

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class BadPatternFinding:
    pattern_id: str
    pattern_type: str
    suggested_action: str
    severity: str
    path: str
    line: int
    entity_line: int
    entity_kind: str
    entity_name: str
    message: str
    pattern: str
    feature: str
    score: float
    source_rule_id: str | None
    evidence: list[dict[str, Any]] = field(default_factory=list)
    history_evidence: list[dict[str, Any]] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class RepairProposal:
    target_id: str
    target_type: str
    suggested_action: str
    provider: str
    model: str | None
    repository_id: str
    path: str
    line: int
    entity_kind: str
    entity_name: str
    feature: str
    status: str
    explanation: str
    diff: str
    replacement_source: str | None
    syntax_valid: bool
    context_preserved: bool
    target_resolved: bool
    new_issue_count: int
    changed_line_count: int
    context_window_tokens: int | None = None
    max_output_tokens: int | None = None
    repair_mode: str | None = None
    validation_errors: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)
