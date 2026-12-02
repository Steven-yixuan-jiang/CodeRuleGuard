#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import os
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from coderuleguard.bad_patterns import load_bad_patterns
from coderuleguard.repairs import (
    DEFAULT_CONTEXT_WINDOW_TOKENS,
    DEFAULT_MAX_CONTEXT_CHARACTERS,
    DEFAULT_MAX_OUTPUT_TOKENS,
    DeterministicRepairClient,
    OpenAICompatibleRepairClient,
    collect_repair_targets,
    generate_llm_repair,
    select_repair_target,
)
from coderuleguard.reviewer import load_rules, review_bad_patterns, review_source


def load_json(path: Path, default: object) -> object:
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else default


def select_demo_examples(examples: list[dict[str, object]], limit: int = 12) -> list[dict[str, object]]:
    grouped: dict[str, list[dict[str, object]]] = {}
    for example in examples:
        if not example.get("source"):
            continue
        repository_id = str(example.get("repository_id", ""))
        grouped.setdefault(repository_id, []).append(example)
    selected: list[dict[str, object]] = []
    while len(selected) < limit:
        added = False
        for repository_id in sorted(grouped):
            if grouped[repository_id]:
                selected.append(grouped[repository_id].pop(0))
                added = True
                if len(selected) >= limit:
                    break
        if not added:
            break
    return selected


def repair_client_metadata(
    provider_id: str,
    client: object,
) -> dict[str, object]:
    return {
        "id": provider_id,
        "provider": getattr(client, "provider", provider_id),
        "model": getattr(client, "model", provider_id),
        "context_window_tokens": getattr(client, "context_window_tokens", None),
        "max_output_tokens": getattr(client, "max_tokens", None),
    }


def select_repair_client(
    clients: dict[str, object],
    requested_provider: str | None,
) -> tuple[str, object]:
    if not clients:
        raise ValueError("repair API is not configured on this server")
    if requested_provider:
        if requested_provider not in clients:
            available = ", ".join(clients)
            raise ValueError(
                f"unknown repair provider {requested_provider!r}; choose from {available}"
            )
        return requested_provider, clients[requested_provider]
    if len(clients) == 1:
        return next(iter(clients.items()))
    if "qwen" in clients:
        return "qwen", clients["qwen"]
    return next(iter(clients.items()))


class DemoHandler(BaseHTTPRequestHandler):
    rules = []
    patterns = []
    summary = {}
    examples = []
    index_html = b""
    repair_clients = {}
    repair_max_context_characters = DEFAULT_MAX_CONTEXT_CHARACTERS

    def _json(self, value: object, status: int = 200) -> None:
        payload = json.dumps(value, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def do_GET(self) -> None:
        path = urlparse(self.path).path
        if path == "/":
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(self.index_html)))
            self.end_headers()
            self.wfile.write(self.index_html)
            return
        if path == "/api/metadata":
            repair_providers = [
                repair_client_metadata(provider_id, client)
                for provider_id, client in self.repair_clients.items()
            ]
            qwen_provider = next(
                (
                    provider
                    for provider in repair_providers
                    if provider["id"] == "qwen"
                ),
                repair_providers[0] if repair_providers else None,
            )
            self._json(
                {
                    "summary": self.summary,
                    "repositories": sorted({rule.repository_id for rule in self.rules}),
                    "repair_enabled": bool(repair_providers),
                    "repair_providers": repair_providers,
                    "repair_provider": (
                        repair_providers[0]["provider"]
                        if len(repair_providers) == 1
                        else "multiple" if repair_providers else None
                    ),
                    "repair_model": (
                        " + ".join(str(provider["model"]) for provider in repair_providers)
                        if repair_providers
                        else None
                    ),
                    "repair_context_tokens": (
                        qwen_provider["context_window_tokens"]
                        if qwen_provider is not None
                        else None
                    ),
                    "repair_max_output_tokens": (
                        qwen_provider["max_output_tokens"]
                        if qwen_provider is not None
                        else None
                    ),
                    "repair_max_context_characters": (
                        self.repair_max_context_characters
                        if repair_providers
                        else None
                    ),
                    "rules": [
                        {
                            "rule_id": rule.rule_id,
                            "repository_id": rule.repository_id,
                            "rule_en": rule.rule_en,
                            "scope": rule.scope,
                            "confidence": rule.confidence,
                        }
                        for rule in self.rules
                    ],
                    "examples": self.examples,
                }
            )
            return
        self._json({"error": "not found"}, status=404)

    def do_POST(self) -> None:
        request_path = urlparse(self.path).path
        if request_path not in {"/api/review", "/api/repair"}:
            self._json({"error": "not found"}, status=404)
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if length < 0 or length > 2_000_000:
                raise ValueError("request is too large")
            payload = json.loads(self.rfile.read(length).decode("utf-8"))
            repository_id = str(payload["repository_id"])
            path = str(payload["path"])
            source = str(payload["source"])
            if request_path == "/api/review":
                findings = review_source(repository_id, path, source, self.rules)
                pattern_findings = review_bad_patterns(
                    repository_id,
                    path,
                    source,
                    self.patterns,
                )
                self._json(
                    {
                        "finding_count": len(findings),
                        "bad_pattern_finding_count": len(pattern_findings),
                        "issue_count": len(findings) + len(pattern_findings),
                        "findings": [finding.to_dict() for finding in findings],
                        "bad_pattern_findings": [
                            finding.to_dict() for finding in pattern_findings
                        ],
                    }
                )
                return
            if not self.repair_clients:
                self._json(
                    {"error": "repair API is not configured on this server"},
                    status=503,
                )
                return
            requested_provider = payload.get("repair_provider")
            provider_id, repair_client = select_repair_client(
                self.repair_clients,
                str(requested_provider) if requested_provider is not None else None,
            )
            target_id = str(payload["target_id"])
            target_line = payload.get("line")
            line = int(target_line) if target_line is not None else None
            targets = collect_repair_targets(
                repository_id,
                path,
                source,
                self.rules,
                self.patterns,
            )
            target = select_repair_target(targets, target_id, line)
            proposal = generate_llm_repair(
                source,
                target,
                self.rules,
                self.patterns,
                repair_client,
                maximum_context_characters=self.repair_max_context_characters,
            )
            proposal_payload = proposal.to_dict()
            proposal_payload["repair_provider_id"] = provider_id
            self._json(proposal_payload)
        except (KeyError, TypeError, ValueError, SyntaxError) as error:
            self._json({"error": str(error)}, status=400)
        except RuntimeError as error:
            self._json({"error": str(error)}, status=502)

    def log_message(self, format_string: str, *args: object) -> None:
        print(f"demo: {format_string % args}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Serve the local CodeRuleGuard demo.")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--results", type=Path, default=PROJECT_ROOT / "results")
    parser.add_argument(
        "--repair-provider",
        choices=("qwen", "deterministic", "both"),
        default=os.environ.get("REPAIR_PROVIDER", "qwen"),
        help="candidate provider(s) for the optional repair endpoint",
    )
    parser.add_argument(
        "--qwen-base-url",
        default=os.environ.get("QWEN_BASE_URL", ""),
    )
    parser.add_argument(
        "--qwen-model",
        default=os.environ.get("QWEN_MODEL", "qwen3-8b-sat"),
    )
    parser.add_argument("--qwen-api-key-env", default="QWEN_API_KEY")
    parser.add_argument(
        "--qwen-context-tokens",
        type=int,
        default=int(
            os.environ.get("QWEN_CONTEXT_TOKENS", DEFAULT_CONTEXT_WINDOW_TOKENS)
        ),
        help="total model context window, including prompt and completion",
    )
    parser.add_argument(
        "--qwen-max-output-tokens",
        type=int,
        default=int(
            os.environ.get("QWEN_MAX_OUTPUT_TOKENS", DEFAULT_MAX_OUTPUT_TOKENS)
        ),
        help="maximum completion tokens reserved for the repair JSON",
    )
    parser.add_argument(
        "--qwen-max-context-chars",
        type=int,
        default=int(
            os.environ.get(
                "QWEN_MAX_CONTEXT_CHARS",
                DEFAULT_MAX_CONTEXT_CHARACTERS,
            )
        ),
        help="maximum source characters sent for one repair target",
    )
    args = parser.parse_args()
    if args.qwen_context_tokens <= 0 or args.qwen_max_output_tokens <= 0:
        parser.error(
            "--qwen-context-tokens and --qwen-max-output-tokens must be positive"
        )
    if args.qwen_max_context_chars <= 0:
        parser.error("--qwen-max-context-chars must be positive")
    DemoHandler.rules = load_rules(args.results / "rules.json")
    DemoHandler.patterns = load_bad_patterns(args.results / "bad_patterns.json")
    DemoHandler.summary = load_json(args.results / "summary.json", {})
    evaluation = load_json(args.results / "synthetic_evaluation.json", {})
    DemoHandler.examples = select_demo_examples(evaluation.get("examples", []))
    DemoHandler.index_html = (PROJECT_ROOT / "demo/index.html").read_bytes()
    DemoHandler.repair_max_context_characters = args.qwen_max_context_chars
    DemoHandler.repair_clients = {}
    api_key = os.environ.get(args.qwen_api_key_env, "")
    if args.repair_provider in {"qwen", "both"} and args.qwen_base_url and api_key:
        DemoHandler.repair_clients["qwen"] = OpenAICompatibleRepairClient(
            args.qwen_base_url,
            api_key,
            args.qwen_model,
            max_tokens=args.qwen_max_output_tokens,
            context_window_tokens=args.qwen_context_tokens,
        )
    if args.repair_provider == "both" and "qwen" not in DemoHandler.repair_clients:
        parser.error(
            "--repair-provider both requires QWEN_BASE_URL and the configured API key"
        )
    if args.repair_provider in {"deterministic", "both"}:
        DemoHandler.repair_clients["deterministic"] = DeterministicRepairClient()
    server = ThreadingHTTPServer((args.host, args.port), DemoHandler)
    print(f"CodeRuleGuard demo: http://{args.host}:{args.port}")
    if DemoHandler.repair_clients:
        print(f"Repair providers: {', '.join(DemoHandler.repair_clients)}")
    else:
        print("Repair providers: advice only")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
