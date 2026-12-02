# Reverse-Mined Bad-Pattern Candidates

Automatically mined candidates: 31.

`missing_expected` denotes repeated omissions relative to a strong positive rule; `historically_removed` denotes structures repeatedly removed in training history. Historical-removal items are candidates with traceable evidence, not manually assigned defect labels.

## CRG-B001 · fastapi

- Type: `missing_expected`; severity: `medium`; suggested action: `restore_missing`
- Pattern: Entities covered by `CRG-005` repeatedly omit the `fastapi` import; treat the omission as an anomalous coding pattern.
- 中文：受 `CRG-005` 约束的实体反复缺少`fastapi` 导入，应将该缺失视为异常编程模式。
- Snapshot anomaly rate: 2/141 (0.014) in train; 0/59 (0.000) in validation
- Quality lower bound: 0.939; history correction direction: 0/0 (N/A); history Wilson lower bound: 0.000
- Scope: `tests`; entity: `module`; feature: `import:fastapi`; source rule: `CRG-005`
- Source: [https://github.com/fastapi/fastapi](https://github.com/fastapi/fastapi) at `a3260d49e97b0072c4c0c161d9f63cc3826584b5`
- Snapshot evidence: `tests/test_translate.py:1 (test_translate)`, `tests/utils.py:1 (utils)`
- History evidence entries: 0

## CRG-B002 · fastapi

- Type: `missing_expected`; severity: `high`; suggested action: `restore_missing`
- Pattern: Entities covered by `CRG-007` repeatedly omit the `pytest.mark.parametrize` decorator; treat the omission as an anomalous coding pattern.
- 中文：受 `CRG-007` 约束的实体反复缺少`pytest.mark.parametrize` 装饰器，应将该缺失视为异常编程模式。
- Snapshot anomaly rate: 3/74 (0.041) in train; 0/12 (0.000) in validation
- Quality lower bound: 0.757; history correction direction: 0/0 (N/A); history Wilson lower bound: 0.000
- Scope: `tests/test_request_params/test_form`; entity: `function`; feature: `decorator:pytest.mark.parametrize`; source rule: `CRG-007`
- Source: [https://github.com/fastapi/fastapi](https://github.com/fastapi/fastapi) at `a3260d49e97b0072c4c0c161d9f63cc3826584b5`
- Snapshot evidence: `tests/test_request_params/test_form/test_nullable_and_defaults.py:462 (test_individual_form_parameters_can_share_an_alias_choice)`, `tests/test_request_params/test_form/test_nullable_and_defaults.py:560 (test_empty_form_model_value_preserves_extra_and_json_strings)`, `tests/test_request_params/test_form/test_nullable_and_defaults.py:1197 (test_form_does_not_change_required_model_fields)`
- History evidence entries: 0

## CRG-B003 · fastapi

- Type: `missing_expected`; severity: `high`; suggested action: `restore_missing`
- Pattern: Entities covered by `CRG-008` repeatedly omit the `pytest.mark.parametrize` decorator; treat the omission as an anomalous coding pattern.
- 中文：受 `CRG-008` 约束的实体反复缺少`pytest.mark.parametrize` 装饰器，应将该缺失视为异常编程模式。
- Snapshot anomaly rate: 3/74 (0.041) in train; 0/12 (0.000) in validation
- Quality lower bound: 0.757; history correction direction: 0/0 (N/A); history Wilson lower bound: 0.000
- Scope: `tests/test_request_params/test_form`; entity: `function`; feature: `decorator:pytest.mark.parametrize`; source rule: `CRG-008`
- Source: [https://github.com/fastapi/fastapi](https://github.com/fastapi/fastapi) at `a3260d49e97b0072c4c0c161d9f63cc3826584b5`
- Snapshot evidence: `tests/test_request_params/test_form/test_nullable_and_defaults.py:462 (test_individual_form_parameters_can_share_an_alias_choice)`, `tests/test_request_params/test_form/test_nullable_and_defaults.py:560 (test_empty_form_model_value_preserves_extra_and_json_strings)`, `tests/test_request_params/test_form/test_nullable_and_defaults.py:1197 (test_form_does_not_change_required_model_fields)`
- History evidence entries: 0

## CRG-B004 · flask

- Type: `missing_expected`; severity: `medium`; suggested action: `restore_missing`
- Pattern: Entities covered by `CRG-015` repeatedly omit the `app.route` decorator; treat the omission as an anomalous coding pattern.
- 中文：受 `CRG-015` 约束的实体反复缺少`app.route` 装饰器，应将该缺失视为异常编程模式。
- Snapshot anomaly rate: 2/22 (0.091) in train; 23/99 (0.232) in validation
- Quality lower bound: 0.675; history correction direction: 4/8 (0.500); history Wilson lower bound: 0.215
- Scope: `tests`; entity: `function`; feature: `decorator:app.route`; source rule: `CRG-015`
- Source: [https://github.com/pallets/flask](https://github.com/pallets/flask) at `49943b5a94413a530761350f04e896f76e8d620e`
- Snapshot evidence: `tests/test_appctx.py:230 (index)`, `tests/test_async.py:61 (bp_index)`, `tests/test_async.py:123 (bp_index)`, `tests/test_basic.py:81 (index)`, `tests/test_basic.py:98 (index)`
- History evidence entries: 5

## CRG-B005 · flask

- Type: `historically_removed`; severity: `medium`; suggested action: `remove_present`
- Pattern: Within `tests`, function entities should avoid the `rv.close` call; training history predominantly removes this structure.
- 中文：在 `tests` 范围内，function 实体应避免`rv.close` 调用；历史训练事件主要表现为删除该结构。
- Snapshot anomaly rate: 0/184 (0.000) in train; 1/679 (0.001) in validation
- Quality lower bound: 0.741; history correction direction: 11/11 (1.000); history Wilson lower bound: 0.741
- Scope: `tests`; entity: `function`; feature: `call:rv.close`; source rule: `N/A`
- Source: [https://github.com/pallets/flask](https://github.com/pallets/flask) at `49943b5a94413a530761350f04e896f76e8d620e`
- Snapshot evidence: `tests/test_testing.py:396 (test_client_pop_all_preserved)`
- History evidence entries: 5

## CRG-B006 · flask

- Type: `missing_expected`; severity: `medium`; suggested action: `restore_missing`
- Pattern: Entities covered by `CRG-017` repeatedly omit the `app.route` decorator; treat the omission as an anomalous coding pattern.
- 中文：受 `CRG-017` 约束的实体反复缺少`app.route` 装饰器，应将该缺失视为异常编程模式。
- Snapshot anomaly rate: 1/14 (0.071) in train; 1/13 (0.077) in validation
- Quality lower bound: 0.667; history correction direction: 0/0 (N/A); history Wilson lower bound: 0.000
- Scope: `tests`; entity: `function`; feature: `decorator:app.route`; source rule: `CRG-017`
- Source: [https://github.com/pallets/flask](https://github.com/pallets/flask) at `49943b5a94413a530761350f04e896f76e8d620e`
- Snapshot evidence: `tests/test_blueprints.py:175 (test_templates_and_static)`, `tests/test_templating.py:113 (test_escaping_without_template_filename)`
- History evidence entries: 0

## CRG-B007 · flask

- Type: `historically_removed`; severity: `medium`; suggested action: `remove_present`
- Pattern: Within `src/flask`, function entities should avoid the `sys.exc_info` call; training history predominantly removes this structure.
- 中文：在 `src/flask` 范围内，function 实体应避免`sys.exc_info` 调用；历史训练事件主要表现为删除该结构。
- Snapshot anomaly rate: 5/176 (0.028) in train; 0/18 (0.000) in validation
- Quality lower bound: 0.438; history correction direction: 3/3 (1.000); history Wilson lower bound: 0.438
- Scope: `src/flask`; entity: `function`; feature: `call:sys.exc_info`; source rule: `N/A`
- Source: [https://github.com/pallets/flask](https://github.com/pallets/flask) at `49943b5a94413a530761350f04e896f76e8d620e`
- Snapshot evidence: `src/flask/app.py:948 (handle_exception)`, `src/flask/app.py:1385 (make_response)`, `src/flask/app.py:1663 (wsgi_app)`, `src/flask/cli.py:102 (_called_with_wrong_args)`, `src/flask/cli.py:249 (locate_app)`
- History evidence entries: 3

## CRG-B008 · httpx

- Type: `historically_removed`; severity: `medium`; suggested action: `remove_present`
- Pattern: Within `tests/client`, function entities should avoid the `pytest.warns` call; training history predominantly removes this structure.
- 中文：在 `tests/client` 范围内，function 实体应避免`pytest.warns` 调用；历史训练事件主要表现为删除该结构。
- Snapshot anomaly rate: 1/168 (0.006) in train; 0/0 (N/A) in validation
- Quality lower bound: 0.510; history correction direction: 4/4 (1.000); history Wilson lower bound: 0.510
- Scope: `tests/client`; entity: `function`; feature: `call:pytest.warns`; source rule: `N/A`
- Source: [https://github.com/encode/httpx](https://github.com/encode/httpx) at `b5addb64f0161ff6bfe94c124ef76f6a1fba5254`
- Snapshot evidence: `tests/client/test_cookies.py:42 (test_set_per_request_cookie_is_deprecated)`
- History evidence entries: 4

## CRG-B009 · httpx

- Type: `historically_removed`; severity: `medium`; suggested action: `remove_present`
- Pattern: Within `tests`, function entities should avoid the `encode_json` call; training history predominantly removes this structure.
- 中文：在 `tests` 范围内，function 实体应避免`encode_json` 调用；历史训练事件主要表现为删除该结构。
- Snapshot anomaly rate: 0/174 (0.000) in train; 0/60 (0.000) in validation
- Quality lower bound: 0.438; history correction direction: 3/3 (1.000); history Wilson lower bound: 0.438
- Scope: `tests`; entity: `function`; feature: `call:encode_json`; source rule: `N/A`
- Source: [https://github.com/encode/httpx](https://github.com/encode/httpx) at `b5addb64f0161ff6bfe94c124ef76f6a1fba5254`
- Snapshot evidence: N/A
- History evidence entries: 3

## CRG-B010 · httpx

- Type: `missing_expected`; severity: `medium`; suggested action: `restore_missing`
- Pattern: Entities covered by `CRG-032` repeatedly omit the `httpx` import; treat the omission as an anomalous coding pattern.
- 中文：受 `CRG-032` 约束的实体反复缺少`httpx` 导入，应将该缺失视为异常编程模式。
- Snapshot anomaly rate: 1/10 (0.100) in train; 1/7 (0.143) in validation
- Quality lower bound: 0.487; history correction direction: 0/0 (N/A); history Wilson lower bound: 0.000
- Scope: `tests`; entity: `module`; feature: `import:httpx`; source rule: `CRG-032`
- Source: [https://github.com/encode/httpx](https://github.com/encode/httpx) at `b5addb64f0161ff6bfe94c124ef76f6a1fba5254`
- Snapshot evidence: `tests/common.py:1 (common)`, `tests/concurrency.py:1 (concurrency)`
- History evidence entries: 0

## CRG-B011 · httpx

- Type: `historically_removed`; severity: `medium`; suggested action: `remove_present`
- Pattern: Within `httpx`, function entities should avoid the `RuntimeError` call; training history predominantly removes this structure.
- 中文：在 `httpx` 范围内，function 实体应避免`RuntimeError` 调用；历史训练事件主要表现为删除该结构。
- Snapshot anomaly rate: 16/361 (0.044) in train; 0/26 (0.000) in validation
- Quality lower bound: 0.301; history correction direction: 3/4 (0.750); history Wilson lower bound: 0.301
- Scope: `httpx`; entity: `function`; feature: `call:RuntimeError`; source rule: `N/A`
- Source: [https://github.com/encode/httpx](https://github.com/encode/httpx) at `b5addb64f0161ff6bfe94c124ef76f6a1fba5254`
- Snapshot evidence: `httpx/_client.py:901 (send)`, `httpx/_client.py:1009 (_send_single_request)`, `httpx/_client.py:1283 (__enter__)`, `httpx/_client.py:1616 (send)`, `httpx/_client.py:1725 (_send_single_request)`
- History evidence entries: 4

## CRG-B012 · httpx

- Type: `missing_expected`; severity: `medium`; suggested action: `restore_missing`
- Pattern: Entities covered by `CRG-033` repeatedly omit the `httpx.Client` call; treat the omission as an anomalous coding pattern.
- 中文：受 `CRG-033` 约束的实体反复缺少`httpx.Client` 调用，应将该缺失视为异常编程模式。
- Snapshot anomaly rate: 2/9 (0.222) in train; 0/3 (0.000) in validation
- Quality lower bound: 0.438; history correction direction: 0/0 (N/A); history Wilson lower bound: 0.000
- Scope: `tests`; entity: `function`; feature: `call:httpx.Client`; source rule: `CRG-033`
- Source: [https://github.com/encode/httpx](https://github.com/encode/httpx) at `b5addb64f0161ff6bfe94c124ef76f6a1fba5254`
- Snapshot evidence: `tests/test_asgi.py:140 (test_asgi_upload)`, `tests/test_asgi.py:184 (test_asgi_disconnect_after_response_complete)`
- History evidence entries: 0

## CRG-B013 · pydantic

- Type: `missing_expected`; severity: `high`; suggested action: `restore_missing`
- Pattern: Entities covered by `CRG-042` repeatedly omit the `BaseModel` base class; treat the omission as an anomalous coding pattern.
- 中文：受 `CRG-042` 约束的实体反复缺少`BaseModel` 基类，应将该缺失视为异常编程模式。
- Snapshot anomaly rate: 62/913 (0.068) in train; 84/393 (0.214) in validation
- Quality lower bound: 0.743; history correction direction: 0/0 (N/A); history Wilson lower bound: 0.000
- Scope: `tests`; entity: `class`; feature: `base:BaseModel`; source rule: `CRG-042`
- Source: [https://github.com/pydantic/pydantic](https://github.com/pydantic/pydantic) at `66ea4aff04c2f18cb79b79a4bd6b87db9f85c353`
- Snapshot evidence: `tests/test_abc.py:58 (RegisteredModel)`, `tests/test_computed_fields.py:624 (MySubModel)`, `tests/test_computed_fields.py:695 (Model)`, `tests/test_computed_fields.py:713 (Model)`, `tests/test_computed_fields.py:804 (SubModel)`
- History evidence entries: 0

## CRG-B014 · pydantic

- Type: `missing_expected`; severity: `medium`; suggested action: `restore_missing`
- Pattern: Entities covered by `CRG-047` repeatedly omit the `BaseModel` base class; treat the omission as an anomalous coding pattern.
- 中文：受 `CRG-047` 约束的实体反复缺少`BaseModel` 基类，应将该缺失视为异常编程模式。
- Snapshot anomaly rate: 30/159 (0.189) in train; 31/132 (0.235) in validation
- Quality lower bound: 0.686; history correction direction: 0/0 (N/A); history Wilson lower bound: 0.000
- Scope: `tests`; entity: `class`; feature: `base:BaseModel`; source rule: `CRG-047`
- Source: [https://github.com/pydantic/pydantic](https://github.com/pydantic/pydantic) at `66ea4aff04c2f18cb79b79a4bd6b87db9f85c353`
- Snapshot evidence: `tests/test_aliases.py:202 (Child)`, `tests/test_aliases.py:246 (Child)`, `tests/test_aliases.py:324 (Child)`, `tests/test_config.py:174 (Model)`, `tests/test_config.py:354 (Child)`
- History evidence entries: 0

## CRG-B015 · pydantic

- Type: `missing_expected`; severity: `high`; suggested action: `restore_missing`
- Pattern: Entities covered by `CRG-037` repeatedly omit the `SchemaValidator` call; treat the omission as an anomalous coding pattern.
- 中文：受 `CRG-037` 约束的实体反复缺少`SchemaValidator` 调用，应将该缺失视为异常编程模式。
- Snapshot anomaly rate: 10/333 (0.030) in train; 4/161 (0.025) in validation
- Quality lower bound: 0.938; history correction direction: 0/0 (N/A); history Wilson lower bound: 0.000
- Scope: `pydantic-core/tests/validators`; entity: `function`; feature: `call:SchemaValidator`; source rule: `CRG-037`
- Source: [https://github.com/pydantic/pydantic](https://github.com/pydantic/pydantic) at `66ea4aff04c2f18cb79b79a4bd6b87db9f85c353`
- Snapshot evidence: `pydantic-core/tests/validators/test_bool.py:97 (test_bool_key)`, `pydantic-core/tests/validators/test_call.py:28 (test_function_call_arguments)`, `pydantic-core/tests/validators/test_dataclasses.py:662 (__init__)`, `pydantic-core/tests/validators/test_dataclasses.py:702 (__init__)`, `pydantic-core/tests/validators/test_dataclasses.py:745 (__init__)`
- History evidence entries: 0

## CRG-B016 · pydantic

- Type: `missing_expected`; severity: `high`; suggested action: `restore_missing`
- Pattern: Entities covered by `CRG-044` repeatedly omit the `pytest.mark.parametrize` decorator; treat the omission as an anomalous coding pattern.
- 中文：受 `CRG-044` 约束的实体反复缺少`pytest.mark.parametrize` 装饰器，应将该缺失视为异常编程模式。
- Snapshot anomaly rate: 14/69 (0.203) in train; 7/45 (0.156) in validation
- Quality lower bound: 0.712; history correction direction: 0/0 (N/A); history Wilson lower bound: 0.000
- Scope: `pydantic-core/tests/validators`; entity: `function`; feature: `decorator:pytest.mark.parametrize`; source rule: `CRG-044`
- Source: [https://github.com/pydantic/pydantic](https://github.com/pydantic/pydantic) at `66ea4aff04c2f18cb79b79a4bd6b87db9f85c353`
- Snapshot evidence: `pydantic-core/tests/validators/test_bool.py:50 (test_bool_strict)`, `pydantic-core/tests/validators/test_complex.py:138 (test_json_complex_strict)`, `pydantic-core/tests/validators/test_complex.py:152 (test_string_complex)`, `pydantic-core/tests/validators/test_deque.py:234 (test_deque_as_dict_keys)`, `pydantic-core/tests/validators/test_dict.py:16 (test_dict)`
- History evidence entries: 0

## CRG-B017 · pydantic

- Type: `missing_expected`; severity: `high`; suggested action: `restore_missing`
- Pattern: Entities covered by `CRG-041` repeatedly omit type annotations; treat the omission as an anomalous coding pattern.
- 中文：受 `CRG-041` 约束的实体反复缺少类型标注，应将该缺失视为异常编程模式。
- Snapshot anomaly rate: 5/207 (0.024) in train; 2/183 (0.011) in validation
- Quality lower bound: 0.961; history correction direction: 0/0 (N/A); history Wilson lower bound: 0.000
- Scope: `pydantic/_internal`; entity: `function`; feature: `annotation`; source rule: `CRG-041`
- Source: [https://github.com/pydantic/pydantic](https://github.com/pydantic/pydantic) at `66ea4aff04c2f18cb79b79a4bd6b87db9f85c353`
- Snapshot evidence: `pydantic/_internal/_config.py:216 (__repr__)`, `pydantic/_internal/_decorators.py:134 (__post_init__)`, `pydantic/_internal/_forward_ref.py:19 (__or__)`, `pydantic/_internal/_forward_ref.py:22 (__ror__)`, `pydantic/_internal/_signature.py:20 (__repr__)`
- History evidence entries: 0

## CRG-B018 · pydantic

- Type: `missing_expected`; severity: `high`; suggested action: `restore_missing`
- Pattern: Entities covered by `CRG-039` repeatedly omit the `SchemaValidator` call; treat the omission as an anomalous coding pattern.
- 中文：受 `CRG-039` 约束的实体反复缺少`SchemaValidator` 调用，应将该缺失视为异常编程模式。
- Snapshot anomaly rate: 2/143 (0.014) in train; 1/77 (0.013) in validation
- Quality lower bound: 0.930; history correction direction: 0/0 (N/A); history Wilson lower bound: 0.000
- Scope: `pydantic-core/tests/validators`; entity: `function`; feature: `call:SchemaValidator`; source rule: `CRG-039`
- Source: [https://github.com/pydantic/pydantic](https://github.com/pydantic/pydantic) at `66ea4aff04c2f18cb79b79a4bd6b87db9f85c353`
- Snapshot evidence: `pydantic-core/tests/validators/test_dataclasses.py:170 (test_aliases)`, `pydantic-core/tests/validators/test_json.py:120 (test_list_int)`, `pydantic-core/tests/validators/test_json.py:133 (test_dict_key)`
- History evidence entries: 0

## CRG-B019 · pydantic

- Type: `missing_expected`; severity: `high`; suggested action: `restore_missing`
- Pattern: Entities covered by `CRG-040` repeatedly omit type annotations; treat the omission as an anomalous coding pattern.
- 中文：受 `CRG-040` 约束的实体反复缺少类型标注，应将该缺失视为异常编程模式。
- Snapshot anomaly rate: 2/483 (0.004) in train; 1/84 (0.012) in validation
- Quality lower bound: 0.936; history correction direction: 0/0 (N/A); history Wilson lower bound: 0.000
- Scope: `pydantic`; entity: `function`; feature: `annotation`; source rule: `CRG-040`
- Source: [https://github.com/pydantic/pydantic](https://github.com/pydantic/pydantic) at `66ea4aff04c2f18cb79b79a4bd6b87db9f85c353`
- Snapshot evidence: `pydantic/mypy.py:439 (__init__)`, `pydantic/networks.py:356 (wrap_val)`, `pydantic/networks.py:574 (wrap_val)`
- History evidence entries: 0

## CRG-B020 · pydantic

- Type: `missing_expected`; severity: `medium`; suggested action: `restore_missing`
- Pattern: Entities covered by `CRG-048` repeatedly omit the `field_validator` decorator; treat the omission as an anomalous coding pattern.
- 中文：受 `CRG-048` 约束的实体反复缺少`field_validator` 装饰器，应将该缺失视为异常编程模式。
- Snapshot anomaly rate: 5/51 (0.098) in train; 2/8 (0.250) in validation
- Quality lower bound: 0.409; history correction direction: 0/0 (N/A); history Wilson lower bound: 0.000
- Scope: `tests`; entity: `function`; feature: `decorator:field_validator`; source rule: `CRG-048`
- Source: [https://github.com/pydantic/pydantic](https://github.com/pydantic/pydantic) at `66ea4aff04c2f18cb79b79a4bd6b87db9f85c353`
- Snapshot evidence: `tests/test_create_model.py:415 (check_a)`, `tests/test_deferred_annotations.py:93 (check)`, `tests/test_main.py:184 (none_check_model_fix)`, `tests/test_root_model.py:49 (check_schema)`, `tests/test_serialize.py:188 (check_fields)`
- History evidence entries: 0

## CRG-B021 · pytest

- Type: `missing_expected`; severity: `high`; suggested action: `restore_missing`
- Pattern: Entities covered by `CRG-053` repeatedly omit type annotations; treat the omission as an anomalous coding pattern.
- 中文：受 `CRG-053` 约束的实体反复缺少类型标注，应将该缺失视为异常编程模式。
- Snapshot anomaly rate: 195/1591 (0.123) in train; 23/650 (0.035) in validation
- Quality lower bound: 0.947; history correction direction: 0/0 (N/A); history Wilson lower bound: 0.000
- Scope: `testing`; entity: `function`; feature: `annotation`; source rule: `CRG-053`
- Source: [https://github.com/pytest-dev/pytest](https://github.com/pytest-dev/pytest) at `fc9a7ef678f64d17f1c03b619f3842ea1d127e74`
- Snapshot evidence: `testing/acceptance_test.py:132 (load)`, `testing/acceptance_test.py:148 (my_dists)`, `testing/acceptance_test.py:655 (pytest_addoption)`, `testing/acceptance_test.py:1173 (load)`, `testing/conftest.py:19 (restore_tracing)`
- History evidence entries: 0

## CRG-B022 · pytest

- Type: `missing_expected`; severity: `high`; suggested action: `restore_missing`
- Pattern: Entities covered by `CRG-052` repeatedly omit type annotations; treat the omission as an anomalous coding pattern.
- 中文：受 `CRG-052` 约束的实体反复缺少类型标注，应将该缺失视为异常编程模式。
- Snapshot anomaly rate: 33/781 (0.042) in train; 33/486 (0.068) in validation
- Quality lower bound: 0.906; history correction direction: 0/0 (N/A); history Wilson lower bound: 0.000
- Scope: `src/_pytest`; entity: `function`; feature: `annotation`; source rule: `CRG-052`
- Source: [https://github.com/pytest-dev/pytest](https://github.com/pytest-dev/pytest) at `fc9a7ef678f64d17f1c03b619f3842ea1d127e74`
- Snapshot evidence: `src/_pytest/approx.py:142 (__bool__)`, `src/_pytest/approx.py:166 (_recursive_sequence_map)`, `src/_pytest/approx.py:270 (_yield_comparisons)`, `src/_pytest/approx.py:386 (_yield_comparisons)`, `src/_pytest/approx.py:479 (_yield_comparisons)`
- History evidence entries: 0

## CRG-B023 · pytest

- Type: `missing_expected`; severity: `high`; suggested action: `restore_missing`
- Pattern: Entities covered by `CRG-050` repeatedly omit the `pytester.runpytest` call; treat the omission as an anomalous coding pattern.
- 中文：受 `CRG-050` 约束的实体反复缺少`pytester.runpytest` 调用，应将该缺失视为异常编程模式。
- Snapshot anomaly rate: 62/357 (0.174) in train; 6/157 (0.038) in validation
- Quality lower bound: 0.919; history correction direction: 0/0 (N/A); history Wilson lower bound: 0.000
- Scope: `testing`; entity: `function`; feature: `call:pytester.runpytest`; source rule: `CRG-050`
- Source: [https://github.com/pytest-dev/pytest](https://github.com/pytest-dev/pytest) at `fc9a7ef678f64d17f1c03b619f3842ea1d127e74`
- Snapshot evidence: `testing/acceptance_test.py:610 (test_double_pytestcmdline)`, `testing/acceptance_test.py:956 (test_calls)`, `testing/acceptance_test.py:1019 (test_with_deselected)`, `testing/acceptance_test.py:1026 (test_with_failing_collection)`, `testing/acceptance_test.py:1275 (test_fixture_values_leak)`
- History evidence entries: 0

## CRG-B024 · pytest

- Type: `missing_expected`; severity: `high`; suggested action: `restore_missing`
- Pattern: Entities covered by `CRG-057` repeatedly omit the `pytester.runpytest` call; treat the omission as an anomalous coding pattern.
- 中文：受 `CRG-057` 约束的实体反复缺少`pytester.runpytest` 调用，应将该缺失视为异常编程模式。
- Snapshot anomaly rate: 3/77 (0.039) in train; 7/83 (0.084) in validation
- Quality lower bound: 0.836; history correction direction: 0/0 (N/A); history Wilson lower bound: 0.000
- Scope: `testing/python`; entity: `function`; feature: `call:pytester.runpytest`; source rule: `CRG-057`
- Source: [https://github.com/pytest-dev/pytest](https://github.com/pytest-dev/pytest) at `fc9a7ef678f64d17f1c03b619f3842ea1d127e74`
- Snapshot evidence: `testing/python/collect.py:1030 (test_issue2369_collect_module_fileext)`, `testing/python/fixtures.py:854 (test_request_garbage)`, `testing/python/fixtures.py:1551 (test_invalid_scope)`, `testing/python/fixtures.py:6103 (test_custom_decorated_fixture_warning)`, `testing/python/fixtures.py:6143 (test_custom_decorated_fixture_above_classmethod_warning)`
- History evidence entries: 0

## CRG-B025 · pytest

- Type: `missing_expected`; severity: `high`; suggested action: `restore_missing`
- Pattern: Entities covered by `CRG-049` repeatedly omit type annotations; treat the omission as an anomalous coding pattern.
- 中文：受 `CRG-049` 约束的实体反复缺少类型标注，应将该缺失视为异常编程模式。
- Snapshot anomaly rate: 7/637 (0.011) in train; 0/228 (0.000) in validation
- Quality lower bound: 0.983; history correction direction: 0/0 (N/A); history Wilson lower bound: 0.000
- Scope: `testing`; entity: `function`; feature: `annotation`; source rule: `CRG-049`
- Source: [https://github.com/pytest-dev/pytest](https://github.com/pytest-dev/pytest) at `fc9a7ef678f64d17f1c03b619f3842ea1d127e74`
- Snapshot evidence: `testing/test_doctest.py:1043 (test_allow_unicode)`, `testing/test_doctest.py:1078 (test_allow_bytes)`, `testing/test_doctest.py:1293 (makeit)`, `testing/test_doctest.py:1367 (test_skipping_wrapped_test)`, `testing/test_doctest.py:1474 (test_fixture_scopes)`
- History evidence entries: 0

## CRG-B026 · pytest

- Type: `missing_expected`; severity: `high`; suggested action: `restore_missing`
- Pattern: Entities covered by `CRG-051` repeatedly omit type annotations; treat the omission as an anomalous coding pattern.
- 中文：受 `CRG-051` 约束的实体反复缺少类型标注，应将该缺失视为异常编程模式。
- Snapshot anomaly rate: 6/487 (0.012) in train; 0/230 (0.000) in validation
- Quality lower bound: 0.984; history correction direction: 0/0 (N/A); history Wilson lower bound: 0.000
- Scope: `testing`; entity: `function`; feature: `annotation`; source rule: `CRG-051`
- Source: [https://github.com/pytest-dev/pytest](https://github.com/pytest-dev/pytest) at `fc9a7ef678f64d17f1c03b619f3842ea1d127e74`
- Snapshot evidence: `testing/test_doctest.py:188 (test_encoding)`, `testing/test_doctest.py:1367 (test_skipping_wrapped_test)`, `testing/test_doctest.py:1474 (test_fixture_scopes)`, `testing/test_doctest.py:1506 (test_fixture_module_doctest_scopes)`, `testing/test_doctest.py:1540 (test_auto_use_request_attributes)`
- History evidence entries: 0

## CRG-B027 · pytest

- Type: `missing_expected`; severity: `high`; suggested action: `restore_missing`
- Pattern: Entities covered by `CRG-054` repeatedly omit type annotations; treat the omission as an anomalous coding pattern.
- 中文：受 `CRG-054` 约束的实体反复缺少类型标注，应将该缺失视为异常编程模式。
- Snapshot anomaly rate: 6/357 (0.017) in train; 0/157 (0.000) in validation
- Quality lower bound: 0.976; history correction direction: 0/0 (N/A); history Wilson lower bound: 0.000
- Scope: `testing`; entity: `function`; feature: `annotation`; source rule: `CRG-054`
- Source: [https://github.com/pytest-dev/pytest](https://github.com/pytest-dev/pytest) at `fc9a7ef678f64d17f1c03b619f3842ea1d127e74`
- Snapshot evidence: `testing/test_doctest.py:188 (test_encoding)`, `testing/test_doctest.py:1474 (test_fixture_scopes)`, `testing/test_doctest.py:1506 (test_fixture_module_doctest_scopes)`, `testing/test_doctest.py:1540 (test_auto_use_request_attributes)`, `testing/test_doctest.py:1735 (test_doctest_report_udiff)`
- History evidence entries: 0

## CRG-B028 · pytest

- Type: `missing_expected`; severity: `medium`; suggested action: `restore_missing`
- Pattern: Entities covered by `CRG-056` repeatedly omit the `pytester.makepyfile` call; treat the omission as an anomalous coding pattern.
- 中文：受 `CRG-056` 约束的实体反复缺少`pytester.makepyfile` 调用，应将该缺失视为异常编程模式。
- Snapshot anomaly rate: 6/87 (0.069) in train; 5/24 (0.208) in validation
- Quality lower bound: 0.595; history correction direction: 0/0 (N/A); history Wilson lower bound: 0.000
- Scope: `testing`; entity: `function`; feature: `call:pytester.makepyfile`; source rule: `CRG-056`
- Source: [https://github.com/pytest-dev/pytest](https://github.com/pytest-dev/pytest) at `fc9a7ef678f64d17f1c03b619f3842ea1d127e74`
- Snapshot evidence: `testing/test_doctest.py:1344 (test_continue_on_failure)`, `testing/test_doctest.py:1658 (test_namespace_fixture_from_rootdir_when_modules_outside_rootdir)`, `testing/test_python_path.py:50 (test_one_dir)`, `testing/test_python_path.py:57 (test_two_dirs)`, `testing/test_python_path.py:64 (test_local_plugin)`
- History evidence entries: 0

## CRG-B029 · pytest

- Type: `missing_expected`; severity: `high`; suggested action: `restore_missing`
- Pattern: Entities covered by `CRG-060` repeatedly omit the `pytest` import; treat the omission as an anomalous coding pattern.
- 中文：受 `CRG-060` 约束的实体反复缺少`pytest` 导入，应将该缺失视为异常编程模式。
- Snapshot anomaly rate: 3/38 (0.079) in train; 0/14 (0.000) in validation
- Quality lower bound: 0.785; history correction direction: 0/0 (N/A); history Wilson lower bound: 0.000
- Scope: `testing`; entity: `module`; feature: `import:pytest`; source rule: `CRG-060`
- Source: [https://github.com/pytest-dev/pytest](https://github.com/pytest-dev/pytest) at `fc9a7ef678f64d17f1c03b619f3842ea1d127e74`
- Snapshot evidence: `testing/test_entry_points.py:1 (test_entry_points)`, `testing/test_link_resolve.py:1 (test_link_resolve)`, `testing/test_setupplan.py:1 (test_setupplan)`
- History evidence entries: 0

## CRG-B030 · pytest

- Type: `missing_expected`; severity: `medium`; suggested action: `restore_missing`
- Pattern: Entities covered by `CRG-059` repeatedly omit the `_pytest` import; treat the omission as an anomalous coding pattern.
- 中文：受 `CRG-059` 约束的实体反复缺少`_pytest` 导入，应将该缺失视为异常编程模式。
- Snapshot anomaly rate: 1/38 (0.026) in train; 2/14 (0.143) in validation
- Quality lower bound: 0.601; history correction direction: 0/0 (N/A); history Wilson lower bound: 0.000
- Scope: `testing`; entity: `module`; feature: `import:_pytest`; source rule: `CRG-059`
- Source: [https://github.com/pytest-dev/pytest](https://github.com/pytest-dev/pytest) at `fc9a7ef678f64d17f1c03b619f3842ea1d127e74`
- Snapshot evidence: `testing/test_entry_points.py:1 (test_entry_points)`, `testing/test_recwarn.py:1 (test_recwarn)`, `testing/typing_checks.py:1 (typing_checks)`
- History evidence entries: 0

## CRG-B031 · pytest

- Type: `missing_expected`; severity: `medium`; suggested action: `restore_missing`
- Pattern: Entities covered by `CRG-058` repeatedly omit the `_pytest` import; treat the omission as an anomalous coding pattern.
- 中文：受 `CRG-058` 约束的实体反复缺少`_pytest` 导入，应将该缺失视为异常编程模式。
- Snapshot anomaly rate: 0/35 (0.000) in train; 2/14 (0.143) in validation
- Quality lower bound: 0.601; history correction direction: 0/0 (N/A); history Wilson lower bound: 0.000
- Scope: `testing`; entity: `module`; feature: `import:_pytest`; source rule: `CRG-058`
- Source: [https://github.com/pytest-dev/pytest](https://github.com/pytest-dev/pytest) at `fc9a7ef678f64d17f1c03b619f3842ea1d127e74`
- Snapshot evidence: `testing/test_recwarn.py:1 (test_recwarn)`, `testing/typing_checks.py:1 (typing_checks)`
- History evidence entries: 0
