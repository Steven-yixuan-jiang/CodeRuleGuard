# Project-Specific Coding Rules

Automatically mined rules: 61.

## CRG-001 · fastapi

- Rule: Within `tests`, modules that already call `TestClient` should call `FastAPI`.
- 中文：在 `tests` 范围内，已经调用 `TestClient`的模块应调用 `FastAPI`。
- Confidence: 1.000; validation: 0.975
- Support: 93/93; validation: 39/40; lift: 3.664
- Validation quality: Wilson lower bound 0.871; train/validation stability 0.975
- Project specificity: 129.300668 (122/447 in project; 0/470 elsewhere); absorbed rules: 1
- Scope: `tests`; consequent: `call:FastAPI`
- Source: [https://github.com/fastapi/fastapi](https://github.com/fastapi/fastapi) at `a3260d49e97b0072c4c0c161d9f63cc3826584b5`
- Evidence: `tests/test_additional_properties.py:6 (test_additional_properties)`, `tests/test_additional_properties_bool.py:15 (test_additional_properties_bool)`, `tests/test_additional_response_extra.py:9 (test_additional_response_extra)`, `tests/test_additional_responses_bad.py:5 (test_additional_responses_bad)`, `tests/test_additional_responses_router.py:11 (test_additional_responses_router)`

## CRG-002 · fastapi

- Rule: Within `tests/test_request_params/test_form`, functions that already call `client.post` should call `TestClient`.
- 中文：在 `tests/test_request_params/test_form` 范围内，已经调用 `client.post`的函数应调用 `TestClient`。
- Confidence: 1.000; validation: 1.0
- Support: 74/74; validation: 12/12; lift: 4.647
- Validation quality: Wilson lower bound 0.757; train/validation stability 1.0
- Project specificity: 2112.91971 (742/3448 in project; 0/9809 elsewhere); absorbed rules: 1
- Scope: `tests/test_request_params/test_form`; consequent: `call:TestClient`
- Source: [https://github.com/fastapi/fastapi](https://github.com/fastapi/fastapi) at `a3260d49e97b0072c4c0c161d9f63cc3826584b5`
- Evidence: `tests/test_request_params/test_form/test_nullable_and_defaults.py:36 (test_empty_string_uses_default)`, `tests/test_request_params/test_form/test_nullable_and_defaults.py:68 (test_empty_integer_uses_default)`, `tests/test_request_params/test_form/test_nullable_and_defaults.py:100 (test_empty_required_string_is_missing)`, `tests/test_request_params/test_form/test_nullable_and_defaults.py:131 (test_empty_required_integer_is_missing)`, `tests/test_request_params/test_form/test_nullable_and_defaults.py:161 (test_empty_form_model_value_uses_default_factory)`

## CRG-003 · fastapi

- Rule: Within `tests/test_request_params/test_form`, functions that already call `response.json` should call `TestClient`.
- 中文：在 `tests/test_request_params/test_form` 范围内，已经调用 `response.json`的函数应调用 `TestClient`。
- Confidence: 1.000; validation: 1.0
- Support: 74/74; validation: 12/12; lift: 4.647
- Validation quality: Wilson lower bound 0.757; train/validation stability 1.0
- Project specificity: 2112.91971 (742/3448 in project; 0/9809 elsewhere); absorbed rules: 1
- Scope: `tests/test_request_params/test_form`; consequent: `call:TestClient`
- Source: [https://github.com/fastapi/fastapi](https://github.com/fastapi/fastapi) at `a3260d49e97b0072c4c0c161d9f63cc3826584b5`
- Evidence: `tests/test_request_params/test_form/test_nullable_and_defaults.py:36 (test_empty_string_uses_default)`, `tests/test_request_params/test_form/test_nullable_and_defaults.py:68 (test_empty_integer_uses_default)`, `tests/test_request_params/test_form/test_nullable_and_defaults.py:100 (test_empty_required_string_is_missing)`, `tests/test_request_params/test_form/test_nullable_and_defaults.py:131 (test_empty_required_integer_is_missing)`, `tests/test_request_params/test_form/test_nullable_and_defaults.py:161 (test_empty_form_model_value_uses_default_factory)`

## CRG-004 · fastapi

- Rule: Within `tests/test_request_params/test_form`, functions whose names contain `read` should use the `app.post` decorator.
- 中文：在 `tests/test_request_params/test_form` 范围内，名称包含 `read` 的函数应使用 `app.post` 装饰器。
- Confidence: 1.000; validation: 1.0
- Support: 87/87; validation: 8/8; lift: 11.159
- Validation quality: Wilson lower bound 0.676; train/validation stability 1.0
- Project specificity: 440.784058 (309/3448 in project; 1/9809 elsewhere); absorbed rules: 0
- Scope: `tests/test_request_params/test_form`; consequent: `decorator:app.post`
- Source: [https://github.com/fastapi/fastapi](https://github.com/fastapi/fastapi) at `a3260d49e97b0072c4c0c161d9f63cc3826584b5`
- Evidence: `tests/test_request_params/test_form/test_nullable_and_defaults.py:28 (read_parameter)`, `tests/test_request_params/test_form/test_nullable_and_defaults.py:32 (read_model)`, `tests/test_request_params/test_form/test_nullable_and_defaults.py:60 (read_parameter)`, `tests/test_request_params/test_form/test_nullable_and_defaults.py:64 (read_model)`, `tests/test_request_params/test_form/test_nullable_and_defaults.py:92 (read_parameter)`

## CRG-005 · fastapi

- Rule: Within `tests`, modules should import `fastapi`.
- 中文：在 `tests` 范围内，模块应导入 `fastapi`。
- Confidence: 0.986; validation: 1.0
- Support: 139/141; validation: 59/59; lift: 1.356
- Validation quality: Wilson lower bound 0.939; train/validation stability 0.985816
- Project specificity: 342.699332 (325/447 in project; 0/470 elsewhere); absorbed rules: 20
- Scope: `tests`; consequent: `import:fastapi`
- Source: [https://github.com/fastapi/fastapi](https://github.com/fastapi/fastapi) at `a3260d49e97b0072c4c0c161d9f63cc3826584b5`
- Evidence: `tests/main.py:3 (main)`, `tests/test_additional_properties.py:1 (test_additional_properties)`, `tests/test_additional_properties_bool.py:1 (test_additional_properties_bool)`, `tests/test_additional_response_extra.py:1 (test_additional_response_extra)`, `tests/test_additional_responses_bad.py:2 (test_additional_responses_bad)`

## CRG-006 · fastapi

- Rule: Within `fastapi`, functions should retain parameter or return type annotations.
- 中文：在 `fastapi` 范围内，函数应保留参数或返回值类型标注。
- Confidence: 1.000; validation: 1.0
- Support: 53/53; validation: 197/197; lift: 1.603
- Validation quality: Wilson lower bound 0.981; train/validation stability 1.0
- Project specificity: 0.93833 (2151/3448 in project; 6521/9809 elsewhere); absorbed rules: 3
- Scope: `fastapi`; consequent: `annotation`
- Source: [https://github.com/fastapi/fastapi](https://github.com/fastapi/fastapi) at `a3260d49e97b0072c4c0c161d9f63cc3826584b5`
- Evidence: `fastapi/background.py:41 (add_task)`, `fastapi/background.py:64 (__call__)`, `fastapi/cli.py:8 (main)`, `fastapi/concurrency.py:25 (contextmanager_in_threadpool)`, `fastapi/concurrency.py:57 (_asynccontextmanager_with_shielded_exit)`

## CRG-007 · fastapi

- Rule: Within `tests/test_request_params/test_form`, functions that already call `TestClient` should use the `pytest.mark.parametrize` decorator.
- 中文：在 `tests/test_request_params/test_form` 范围内，已经调用 `TestClient`的函数应使用 `pytest.mark.parametrize` 装饰器。
- Confidence: 0.959; validation: 1.0
- Support: 71/74; validation: 12/12; lift: 6.218
- Validation quality: Wilson lower bound 0.757; train/validation stability 0.959459
- Project specificity: 1.994379 (532/3448 in project; 759/9809 elsewhere); absorbed rules: 1
- Scope: `tests/test_request_params/test_form`; consequent: `decorator:pytest.mark.parametrize`
- Source: [https://github.com/fastapi/fastapi](https://github.com/fastapi/fastapi) at `a3260d49e97b0072c4c0c161d9f63cc3826584b5`
- Evidence: `tests/test_request_params/test_form/test_nullable_and_defaults.py:19 (test_empty_string_uses_default)`, `tests/test_request_params/test_form/test_nullable_and_defaults.py:51 (test_empty_integer_uses_default)`, `tests/test_request_params/test_form/test_nullable_and_defaults.py:83 (test_empty_required_string_is_missing)`, `tests/test_request_params/test_form/test_nullable_and_defaults.py:114 (test_empty_required_integer_is_missing)`, `tests/test_request_params/test_form/test_nullable_and_defaults.py:145 (test_empty_form_model_value_uses_default_factory)`

## CRG-008 · fastapi

- Rule: Within `tests/test_request_params/test_form`, functions that already call `client.post` should use the `pytest.mark.parametrize` decorator.
- 中文：在 `tests/test_request_params/test_form` 范围内，已经调用 `client.post`的函数应使用 `pytest.mark.parametrize` 装饰器。
- Confidence: 0.959; validation: 1.0
- Support: 71/74; validation: 12/12; lift: 6.218
- Validation quality: Wilson lower bound 0.757; train/validation stability 0.959459
- Project specificity: 1.994379 (532/3448 in project; 759/9809 elsewhere); absorbed rules: 1
- Scope: `tests/test_request_params/test_form`; consequent: `decorator:pytest.mark.parametrize`
- Source: [https://github.com/fastapi/fastapi](https://github.com/fastapi/fastapi) at `a3260d49e97b0072c4c0c161d9f63cc3826584b5`
- Evidence: `tests/test_request_params/test_form/test_nullable_and_defaults.py:19 (test_empty_string_uses_default)`, `tests/test_request_params/test_form/test_nullable_and_defaults.py:51 (test_empty_integer_uses_default)`, `tests/test_request_params/test_form/test_nullable_and_defaults.py:83 (test_empty_required_string_is_missing)`, `tests/test_request_params/test_form/test_nullable_and_defaults.py:114 (test_empty_required_integer_is_missing)`, `tests/test_request_params/test_form/test_nullable_and_defaults.py:145 (test_empty_form_model_value_uses_default_factory)`

## CRG-009 · fastapi

- Rule: Within `tests`, functions that already use the `app.post` decorator should retain parameter or return type annotations.
- 中文：在 `tests` 范围内，已经使用 `app.post` 装饰器的函数应保留参数或返回值类型标注。
- Confidence: 1.000; validation: 1.0
- Support: 96/96; validation: 83/83; lift: 1.603
- Validation quality: Wilson lower bound 0.956; train/validation stability 1.0
- Project specificity: 0.93833 (2151/3448 in project; 6521/9809 elsewhere); absorbed rules: 0
- Scope: `tests`; consequent: `annotation`
- Source: [https://github.com/fastapi/fastapi](https://github.com/fastapi/fastapi) at `a3260d49e97b0072c4c0c161d9f63cc3826584b5`
- Evidence: `tests/test_additional_properties.py:14 (foo)`, `tests/test_additional_properties_bool.py:19 (post)`, `tests/test_body_alias_choices.py:13 (read_embedded)`, `tests/test_body_alias_choices.py:27 (read_multiple)`, `tests/test_body_alias_choices.py:164 (read)`

## CRG-010 · fastapi

- Rule: Within `tests`, functions that already call `websocket.accept` should use `async def`.
- 中文：在 `tests` 范围内，已经调用 `websocket.accept`的函数应使用 `async def`。
- Confidence: 1.000; validation: 1.0
- Support: 20/20; validation: 7/7; lift: 6.828
- Validation quality: Wilson lower bound 0.646; train/validation stability 1.0
- Project specificity: 9.049979 (505/3448 in project; 158/9809 elsewhere); absorbed rules: 0
- Scope: `tests`; consequent: `async`
- Source: [https://github.com/fastapi/fastapi](https://github.com/fastapi/fastapi) at `a3260d49e97b0072c4c0c161d9f63cc3826584b5`
- Evidence: `tests/test_dependency_after_yield_websockets.py:50 (websocket_endpoint)`, `tests/test_dependency_after_yield_websockets.py:57 (websocket_endpoint_broken)`, `tests/test_dependency_yield_scope_websockets.py:76 (function_scope)`, `tests/test_dependency_yield_scope_websockets.py:82 (request_scope)`, `tests/test_dependency_yield_scope_websockets.py:88 (get_stream_session)`

## CRG-011 · fastapi

- Rule: Within `tests/test_request_params/test_form`, classes should inherit `BaseModel`.
- 中文：在 `tests/test_request_params/test_form` 范围内，类应继承 `BaseModel`。
- Confidence: 1.000; validation: 1.0
- Support: 48/48; validation: 4/4; lift: 1.474
- Validation quality: Wilson lower bound 0.510; train/validation stability 1.0
- Project specificity: 1.380731 (312/460 in project; 1709/3483 elsewhere); absorbed rules: 6
- Scope: `tests/test_request_params/test_form`; consequent: `base:BaseModel`
- Source: [https://github.com/fastapi/fastapi](https://github.com/fastapi/fastapi) at `a3260d49e97b0072c4c0c161d9f63cc3826584b5`
- Evidence: `tests/test_request_params/test_form/test_nullable_and_defaults.py:25 (Model)`, `tests/test_request_params/test_form/test_nullable_and_defaults.py:57 (Model)`, `tests/test_request_params/test_form/test_nullable_and_defaults.py:89 (Model)`, `tests/test_request_params/test_form/test_nullable_and_defaults.py:120 (Model)`, `tests/test_request_params/test_form/test_nullable_and_defaults.py:150 (Model)`

## CRG-012 · fastapi

- Rule: Within `tests`, functions that already call `websocket.close` should use `async def`.
- 中文：在 `tests` 范围内，已经调用 `websocket.close`的函数应使用 `async def`。
- Confidence: 1.000; validation: 1.0
- Support: 14/14; validation: 6/6; lift: 6.828
- Validation quality: Wilson lower bound 0.610; train/validation stability 1.0
- Project specificity: 9.049979 (505/3448 in project; 158/9809 elsewhere); absorbed rules: 0
- Scope: `tests`; consequent: `async`
- Source: [https://github.com/fastapi/fastapi](https://github.com/fastapi/fastapi) at `a3260d49e97b0072c4c0c161d9f63cc3826584b5`
- Evidence: `tests/test_frontend.py:1002 (websocket_endpoint)`, `tests/test_path_alias_choices.py:33 (read_websocket)`, `tests/test_security_http_bearer.py:57 (read_user_websocket)`, `tests/test_validation_error_context.py:71 (websocket_endpoint)`, `tests/test_validation_error_context.py:78 (subapp_websocket_endpoint)`

## CRG-013 · flask

- Rule: Within `src/flask`, functions should retain parameter or return type annotations.
- 中文：在 `src/flask` 范围内，函数应保留参数或返回值类型标注。
- Confidence: 1.000; validation: 1.0; history +16/-9
- Support: 176/176; validation: 18/18; lift: 1.704
- Validation quality: Wilson lower bound 0.824; train/validation stability 1.0
- Project specificity: 0.89278 (301/513 in project; 8371/12744 elsewhere); absorbed rules: 1
- Scope: `src/flask`; consequent: `annotation`
- Source: [https://github.com/pallets/flask](https://github.com/pallets/flask) at `49943b5a94413a530761350f04e896f76e8d620e`
- Evidence: `src/flask/app.py:72 (_make_timedelta)`, `src/flask/app.py:84 (remove_ctx)`, `src/flask/app.py:85 (wrapper)`, `src/flask/app.py:96 (add_ctx)`, `src/flask/app.py:97 (wrapper)`

## CRG-014 · flask

- Rule: Within `src/flask/sansio`, functions should retain parameter or return type annotations.
- 中文：在 `src/flask/sansio` 范围内，函数应保留参数或返回值类型标注。
- Confidence: 1.000; validation: 1.0; history +16/-4
- Support: 39/39; validation: 76/76; lift: 1.704
- Validation quality: Wilson lower bound 0.952; train/validation stability 1.0
- Project specificity: 0.89278 (301/513 in project; 8371/12744 elsewhere); absorbed rules: 7
- Scope: `src/flask/sansio`; consequent: `annotation`
- Source: [https://github.com/pallets/flask](https://github.com/pallets/flask) at `49943b5a94413a530761350f04e896f76e8d620e`
- Evidence: `src/flask/sansio/app.py:53 (_make_timedelta)`, `src/flask/sansio/app.py:280 (__init__)`, `src/flask/sansio/app.py:411 (_check_setup_finished)`, `src/flask/sansio/app.py:424 (name)`, `src/flask/sansio/app.py:441 (logger)`

## CRG-015 · flask

- Rule: Within `tests`, functions whose names contain `index` should use the `app.route` decorator.
- 中文：在 `tests` 范围内，名称包含 `index` 的函数应使用 `app.route` 装饰器。
- Confidence: 0.909; validation: 0.767677; history +4/-4
- Support: 20/22; validation: 76/99; lift: 12.604
- Validation quality: Wilson lower bound 0.675; train/validation stability 0.858586
- Project specificity: 940.481553 (37/513 in project; 0/12744 elsewhere); absorbed rules: 0
- Scope: `tests`; consequent: `decorator:app.route`
- Source: [https://github.com/pallets/flask](https://github.com/pallets/flask) at `49943b5a94413a530761350f04e896f76e8d620e`
- Evidence: `tests/test_logging.py:55 (index)`, `tests/test_logging.py:87 (index)`, `tests/test_regression.py:12 (index)`, `tests/test_subclassing.py:14 (index)`, `tests/test_templating.py:16 (index)`

## CRG-016 · flask

- Rule: Within `tests`, functions whose names contain `boolean` should call `isinstance`.
- 中文：在 `tests` 范围内，名称包含 `boolean` 的函数应调用 `isinstance`。
- Confidence: 1.000; validation: 1.0; history +6/-0
- Support: 11/11; validation: 12/12; lift: 12.512
- Validation quality: Wilson lower bound 0.757; train/validation stability 1.0
- Project specificity: 1.528646 (41/513 in project; 679/12744 elsewhere); absorbed rules: 0
- Scope: `tests`; consequent: `call:isinstance`
- Source: [https://github.com/pallets/flask](https://github.com/pallets/flask) at `49943b5a94413a530761350f04e896f76e8d620e`
- Evidence: `tests/test_templating.py:244 (boolean)`, `tests/test_templating.py:252 (boolean_2)`, `tests/test_templating.py:260 (boolean_3)`, `tests/test_templating.py:268 (boolean_4)`, `tests/test_templating.py:277 (boolean)`

## CRG-017 · flask

- Rule: Within `tests`, functions that already call `flask.render_template` should use the `app.route` decorator.
- 中文：在 `tests` 范围内，已经调用 `flask.render_template`的函数应使用 `app.route` 装饰器。
- Confidence: 0.929; validation: 0.923077
- Support: 13/14; validation: 12/13; lift: 12.875
- Validation quality: Wilson lower bound 0.667; train/validation stability 0.994506
- Project specificity: 940.481553 (37/513 in project; 0/12744 elsewhere); absorbed rules: 0
- Scope: `tests`; consequent: `decorator:app.route`
- Source: [https://github.com/pallets/flask](https://github.com/pallets/flask) at `49943b5a94413a530761350f04e896f76e8d620e`
- Evidence: `tests/test_templating.py:16 (index)`, `tests/test_templating.py:74 (index)`, `tests/test_templating.py:94 (index)`, `tests/test_templating.py:192 (index)`, `tests/test_templating.py:206 (index)`

## CRG-018 · flask

- Rule: Within `tests`, modules should import `flask`.
- 中文：在 `tests` 范围内，模块应导入 `flask`。
- Confidence: 1.000; validation: 1.0
- Support: 9/9; validation: 10/10; lift: 1.769
- Validation quality: Wilson lower bound 0.722; train/validation stability 1.0
- Project specificity: 491.0625 (26/46 in project; 0/871 elsewhere); absorbed rules: 1
- Scope: `tests`; consequent: `import:flask`
- Source: [https://github.com/pallets/flask](https://github.com/pallets/flask) at `49943b5a94413a530761350f04e896f76e8d620e`
- Evidence: `tests/conftest.py:6 (conftest)`, `tests/test_config.py:7 (test_config)`, `tests/test_instance_config.py:5 (test_instance_config)`, `tests/test_logging.py:7 (test_logging)`, `tests/test_regression.py:1 (test_regression)`

## CRG-019 · flask

- Rule: Within `examples/celery/src/task_app`, functions should retain parameter or return type annotations.
- 中文：在 `examples/celery/src/task_app` 范围内，函数应保留参数或返回值类型标注。
- Confidence: 1.000; validation: 1.0
- Support: 7/7; validation: 4/4; lift: 1.704
- Validation quality: Wilson lower bound 0.510; train/validation stability 1.0
- Project specificity: 0.89278 (301/513 in project; 8371/12744 elsewhere); absorbed rules: 0
- Scope: `examples/celery/src/task_app`; consequent: `annotation`
- Source: [https://github.com/pallets/flask](https://github.com/pallets/flask) at `49943b5a94413a530761350f04e896f76e8d620e`
- Evidence: `examples/celery/src/task_app/tasks.py:8 (add)`, `examples/celery/src/task_app/tasks.py:13 (block)`, `examples/celery/src/task_app/tasks.py:18 (process)`, `examples/celery/src/task_app/views.py:11 (result)`, `examples/celery/src/task_app/views.py:22 (add)`

## CRG-020 · flask

- Rule: Within `examples/tutorial/flaskr`, functions that already call `url_for` should call `redirect`.
- 中文：在 `examples/tutorial/flaskr` 范围内，已经调用 `url_for`的函数应调用 `redirect`。
- Confidence: 1.000; validation: 1.0
- Support: 4/4; validation: 3/3; lift: 128.250
- Validation quality: Wilson lower bound 0.438; train/validation stability 1.0
- Project specificity: 123.747573 (4/513 in project; 0/12744 elsewhere); absorbed rules: 1
- Scope: `examples/tutorial/flaskr`; consequent: `call:redirect`
- Source: [https://github.com/pallets/flask](https://github.com/pallets/flask) at `49943b5a94413a530761350f04e896f76e8d620e`
- Evidence: `examples/tutorial/flaskr/auth.py:25 (wrapped_view)`, `examples/tutorial/flaskr/auth.py:77 (register)`, `examples/tutorial/flaskr/auth.py:105 (login)`, `examples/tutorial/flaskr/auth.py:116 (logout)`

## CRG-021 · flask

- Rule: Within `src/flask`, modules that already import `helpers` should import `globals`.
- 中文：在 `src/flask` 范围内，已经导入 `helpers`的模块应导入 `globals`。
- Confidence: 1.000; validation: 1.0
- Support: 4/4; validation: 3/3; lift: 6.571
- Validation quality: Wilson lower bound 0.438; train/validation stability 1.0
- Project specificity: 145.5 (7/46 in project; 0/871 elsewhere); absorbed rules: 0
- Scope: `src/flask`; consequent: `import:globals`
- Source: [https://github.com/pallets/flask](https://github.com/pallets/flask) at `49943b5a94413a530761350f04e896f76e8d620e`
- Evidence: `src/flask/app.py:33 (app)`, `src/flask/cli.py:23 (cli)`, `src/flask/ctx.py:12 (ctx)`, `src/flask/templating.py:11 (templating)`

## CRG-022 · flask

- Rule: Within `src/flask/sansio`, functions whose names contain `add` should use the `setupmethod` decorator.
- 中文：在 `src/flask/sansio` 范围内，名称包含 `add` 的函数应使用 `setupmethod` 装饰器。
- Confidence: 1.000; validation: 0.833333
- Support: 4/4; validation: 5/6; lift: 51.300
- Validation quality: Wilson lower bound 0.436; train/validation stability 0.833333
- Project specificity: 272.24466 (10/513 in project; 0/12744 elsewhere); absorbed rules: 0
- Scope: `src/flask/sansio`; consequent: `decorator:setupmethod`
- Source: [https://github.com/pallets/flask](https://github.com/pallets/flask) at `49943b5a94413a530761350f04e896f76e8d620e`
- Evidence: `src/flask/sansio/app.py:605 (add_url_rule)`, `src/flask/sansio/app.py:699 (add_template_filter)`, `src/flask/sansio/app.py:756 (add_template_test)`, `src/flask/sansio/app.py:810 (add_template_global)`

## CRG-023 · flask

- Rule: Within `tests`, functions that already call `app.jinja_env.filters` should call `app.jinja_env.filters.keys`.
- 中文：在 `tests` 范围内，已经调用 `app.jinja_env.filters`的函数应调用 `app.jinja_env.filters.keys`。
- Confidence: 1.000; validation: 1.0
- Support: 4/4; validation: 4/4; lift: 128.250
- Validation quality: Wilson lower bound 0.510; train/validation stability 1.0
- Project specificity: 123.747573 (4/513 in project; 0/12744 elsewhere); absorbed rules: 1
- Scope: `tests`; consequent: `call:app.jinja_env.filters.keys`
- Source: [https://github.com/pallets/flask](https://github.com/pallets/flask) at `49943b5a94413a530761350f04e896f76e8d620e`
- Evidence: `tests/test_templating.py:128 (test_template_filter)`, `tests/test_templating.py:162 (test_add_template_filter)`, `tests/test_templating.py:172 (test_template_filter_with_name)`, `tests/test_templating.py:182 (test_add_template_filter_with_name)`

## CRG-024 · flask

- Rule: Within `tests`, functions that already call `app.jinja_env.tests` should call `app.jinja_env.tests.keys`.
- 中文：在 `tests` 范围内，已经调用 `app.jinja_env.tests`的函数应调用 `app.jinja_env.tests.keys`。
- Confidence: 1.000; validation: 1.0
- Support: 4/4; validation: 4/4; lift: 128.250
- Validation quality: Wilson lower bound 0.510; train/validation stability 1.0
- Project specificity: 123.747573 (4/513 in project; 0/12744 elsewhere); absorbed rules: 1
- Scope: `tests`; consequent: `call:app.jinja_env.tests.keys`
- Source: [https://github.com/pallets/flask](https://github.com/pallets/flask) at `49943b5a94413a530761350f04e896f76e8d620e`
- Evidence: `tests/test_templating.py:246 (test_template_test)`, `tests/test_templating.py:280 (test_add_template_test)`, `tests/test_templating.py:290 (test_template_test_with_name)`, `tests/test_templating.py:300 (test_add_template_test_with_name)`

## CRG-025 · httpx

- Rule: Within `httpx`, functions should retain parameter or return type annotations.
- 中文：在 `httpx` 范围内，函数应保留参数或返回值类型标注。
- Confidence: 1.000; validation: 1.0; history +16/-29
- Support: 361/361; validation: 26/26; lift: 1.603
- Validation quality: Wilson lower bound 0.871; train/validation stability 1.0
- Project specificity: 0.950232 (524/840 in project; 8148/12417 elsewhere); absorbed rules: 5
- Scope: `httpx`; consequent: `annotation`
- Source: [https://github.com/encode/httpx](https://github.com/encode/httpx) at `b5addb64f0161ff6bfe94c124ef76f6a1fba5254`
- Evidence: `httpx/__init__.py:18 (main)`, `httpx/_auth.py:38 (auth_flow)`, `httpx/_auth.py:62 (sync_auth_flow)`, `httpx/_auth.py:87 (async_auth_flow)`, `httpx/_auth.py:119 (__init__)`

## CRG-026 · httpx

- Rule: Within `tests`, functions that already use the `pytest.mark.anyio` decorator should use `async def`.
- 中文：在 `tests` 范围内，已经使用 `pytest.mark.anyio` 装饰器的函数应使用 `async def`。
- Confidence: 1.000; validation: 1.0
- Support: 34/34; validation: 5/5; lift: 5.676
- Validation quality: Wilson lower bound 0.566; train/validation stability 1.0
- Project specificity: 4.259034 (148/840 in project; 515/12417 elsewhere); absorbed rules: 0
- Scope: `tests`; consequent: `async`
- Source: [https://github.com/encode/httpx](https://github.com/encode/httpx) at `b5addb64f0161ff6bfe94c124ef76f6a1fba5254`
- Evidence: `tests/test_asgi.py:74 (test_asgi_transport)`, `tests/test_asgi.py:84 (test_asgi_transport_no_body)`, `tests/test_asgi.py:94 (test_asgi)`, `tests/test_asgi.py:104 (test_asgi_urlencoded_path)`, `tests/test_asgi.py:115 (test_asgi_raw_path)`

## CRG-027 · httpx

- Rule: Within `tests`, functions whose names contain `timeout` should call `httpx.Timeout`.
- 中文：在 `tests` 范围内，名称包含 `timeout` 的函数应调用 `httpx.Timeout`。
- Confidence: 1.000; validation: 1.0
- Support: 11/11; validation: 5/5; lift: 70.000
- Validation quality: Wilson lower bound 0.566; train/validation stability 1.0
- Project specificity: 191.74228 (12/840 in project; 0/12417 elsewhere); absorbed rules: 0
- Scope: `tests`; consequent: `call:httpx.Timeout`
- Source: [https://github.com/encode/httpx](https://github.com/encode/httpx) at `b5addb64f0161ff6bfe94c124ef76f6a1fba5254`
- Evidence: `tests/test_config.py:104 (test_timeout_eq)`, `tests/test_config.py:109 (test_timeout_all_parameters_set)`, `tests/test_config.py:114 (test_timeout_from_nothing)`, `tests/test_config.py:122 (test_timeout_from_none)`, `tests/test_config.py:127 (test_timeout_from_one_none_value)`

## CRG-028 · httpx

- Rule: Within `tests`, functions that already call `httpx.AsyncClient` should use `async def`.
- 中文：在 `tests` 范围内，已经调用 `httpx.AsyncClient`的函数应使用 `async def`。
- Confidence: 1.000; validation: 1.0
- Support: 10/10; validation: 5/5; lift: 5.676
- Validation quality: Wilson lower bound 0.566; train/validation stability 1.0
- Project specificity: 4.259034 (148/840 in project; 515/12417 elsewhere); absorbed rules: 0
- Scope: `tests`; consequent: `async`
- Source: [https://github.com/encode/httpx](https://github.com/encode/httpx) at `b5addb64f0161ff6bfe94c124ef76f6a1fba5254`
- Evidence: `tests/test_asgi.py:94 (test_asgi)`, `tests/test_asgi.py:104 (test_asgi_urlencoded_path)`, `tests/test_asgi.py:115 (test_asgi_raw_path)`, `tests/test_asgi.py:126 (test_asgi_raw_path_should_not_include_querystring_portion)`, `tests/test_asgi.py:140 (test_asgi_upload)`

## CRG-029 · httpx

- Rule: Within `tests`, functions that already call `httpx.AsyncClient` should use the `pytest.mark.anyio` decorator.
- 中文：在 `tests` 范围内，已经调用 `httpx.AsyncClient`的函数应使用 `pytest.mark.anyio` 装饰器。
- Confidence: 1.000; validation: 1.0
- Support: 10/10; validation: 5/5; lift: 12.353
- Validation quality: Wilson lower bound 0.566; train/validation stability 1.0
- Project specificity: 339.236342 (68/840 in project; 2/12417 elsewhere); absorbed rules: 0
- Scope: `tests`; consequent: `decorator:pytest.mark.anyio`
- Source: [https://github.com/encode/httpx](https://github.com/encode/httpx) at `b5addb64f0161ff6bfe94c124ef76f6a1fba5254`
- Evidence: `tests/test_asgi.py:93 (test_asgi)`, `tests/test_asgi.py:103 (test_asgi_urlencoded_path)`, `tests/test_asgi.py:114 (test_asgi_raw_path)`, `tests/test_asgi.py:125 (test_asgi_raw_path_should_not_include_querystring_portion)`, `tests/test_asgi.py:139 (test_asgi_upload)`

## CRG-030 · httpx

- Rule: Within `httpx`, functions whose names contain `aiter` should use `async def`.
- 中文：在 `httpx` 范围内，名称包含 `aiter` 的函数应使用 `async def`。
- Confidence: 1.000; validation: 1.0
- Support: 7/7; validation: 3/3; lift: 5.676
- Validation quality: Wilson lower bound 0.438; train/validation stability 1.0
- Project specificity: 4.259034 (148/840 in project; 515/12417 elsewhere); absorbed rules: 0
- Scope: `httpx`; consequent: `async`
- Source: [https://github.com/encode/httpx](https://github.com/encode/httpx) at `b5addb64f0161ff6bfe94c124ef76f6a1fba5254`
- Evidence: `httpx/_client.py:175 (__aiter__)`, `httpx/_models.py:982 (aiter_bytes)`, `httpx/_models.py:1007 (aiter_text)`, `httpx/_models.py:1028 (aiter_lines)`, `httpx/_models.py:1037 (aiter_raw)`

## CRG-031 · httpx

- Rule: Within `tests`, modules that already import `pytest` should import `httpx`.
- 中文：在 `tests` 范围内，已经导入 `pytest`的模块应导入 `httpx`。
- Confidence: 1.000; validation: 1.0
- Support: 8/8; validation: 4/4; lift: 2.000
- Validation quality: Wilson lower bound 0.510; train/validation stability 1.0
- Project specificity: 62.785714 (20/40 in project; 6/877 elsewhere); absorbed rules: 0
- Scope: `tests`; consequent: `import:httpx`
- Source: [https://github.com/encode/httpx](https://github.com/encode/httpx) at `b5addb64f0161ff6bfe94c124ef76f6a1fba5254`
- Evidence: `tests/conftest.py:20 (conftest)`, `tests/test_asgi.py:5 (test_asgi)`, `tests/test_auth.py:11 (test_auth)`, `tests/test_config.py:8 (test_config)`, `tests/test_content.py:6 (test_content)`

## CRG-032 · httpx

- Rule: Within `tests`, modules should import `httpx`.
- 中文：在 `tests` 范围内，模块应导入 `httpx`。
- Confidence: 0.900; validation: 0.857143
- Support: 9/10; validation: 6/7; lift: 1.800
- Validation quality: Wilson lower bound 0.487; train/validation stability 0.957143
- Project specificity: 62.785714 (20/40 in project; 6/877 elsewhere); absorbed rules: 0
- Scope: `tests`; consequent: `import:httpx`
- Source: [https://github.com/encode/httpx](https://github.com/encode/httpx) at `b5addb64f0161ff6bfe94c124ef76f6a1fba5254`
- Evidence: `tests/conftest.py:20 (conftest)`, `tests/test_asgi.py:5 (test_asgi)`, `tests/test_auth.py:11 (test_auth)`, `tests/test_config.py:8 (test_config)`, `tests/test_content.py:6 (test_content)`

## CRG-033 · httpx

- Rule: Within `tests`, functions that already call `client.post` should call `httpx.Client`.
- 中文：在 `tests` 范围内，已经调用 `client.post`的函数应调用 `httpx.Client`。
- Confidence: 0.778; validation: 1.0
- Support: 7/9; validation: 3/3; lift: 7.101
- Validation quality: Wilson lower bound 0.438; train/validation stability 0.777778
- Project specificity: 1371.694774 (92/840 in project; 0/12417 elsewhere); absorbed rules: 0
- Scope: `tests`; consequent: `call:httpx.Client`
- Source: [https://github.com/encode/httpx](https://github.com/encode/httpx) at `b5addb64f0161ff6bfe94c124ef76f6a1fba5254`
- Evidence: `tests/test_multipart.py:18 (test_multipart)`, `tests/test_multipart.py:58 (test_multipart_explicit_boundary)`, `tests/test_multipart.py:87 (test_multipart_header_without_boundary)`, `tests/test_multipart.py:99 (test_multipart_invalid_key)`, `tests/test_multipart.py:115 (test_multipart_invalid_value)`

## CRG-034 · httpx

- Rule: Within `tests/models`, functions whose names contain `body` should retain parameter or return type annotations.
- 中文：在 `tests/models` 范围内，名称包含 `body` 的函数应保留参数或返回值类型标注。
- Confidence: 1.000; validation: 1.0
- Support: 5/5; validation: 4/4; lift: 1.603
- Validation quality: Wilson lower bound 0.510; train/validation stability 1.0
- Project specificity: 0.950232 (524/840 in project; 8148/12417 elsewhere); absorbed rules: 0
- Scope: `tests/models`; consequent: `annotation`
- Source: [https://github.com/encode/httpx](https://github.com/encode/httpx) at `b5addb64f0161ff6bfe94c124ef76f6a1fba5254`
- Evidence: `tests/models/test_requests.py:103 (streaming_body)`, `tests/models/test_requests.py:112 (streaming_body)`, `tests/models/test_requests.py:128 (streaming_body)`, `tests/models/test_requests.py:154 (streaming_body)`, `tests/models/test_requests.py:197 (streaming_body)`

## CRG-035 · httpx

- Rule: Within `tests/models`, modules should import `httpx`.
- 中文：在 `tests/models` 范围内，模块应导入 `httpx`。
- Confidence: 0.750; validation: 1.0
- Support: 3/4; validation: 3/3; lift: 1.500
- Validation quality: Wilson lower bound 0.438; train/validation stability 0.75
- Project specificity: 62.785714 (20/40 in project; 6/877 elsewhere); absorbed rules: 0
- Scope: `tests/models`; consequent: `import:httpx`
- Source: [https://github.com/encode/httpx](https://github.com/encode/httpx) at `b5addb64f0161ff6bfe94c124ef76f6a1fba5254`
- Evidence: `tests/models/test_requests.py:6 (test_requests)`, `tests/models/test_url.py:3 (test_url)`, `tests/models/test_whatwg.py:9 (test_whatwg)`

## CRG-036 · httpx

- Rule: Within `tests/models`, modules should import `pytest`.
- 中文：在 `tests/models` 范围内，模块应导入 `pytest`。
- Confidence: 0.750; validation: 1.0
- Support: 3/4; validation: 3/3; lift: 1.765
- Validation quality: Wilson lower bound 0.438; train/validation stability 0.75
- Project specificity: 0.914355 (17/40 in project; 411/877 elsewhere); absorbed rules: 0
- Scope: `tests/models`; consequent: `import:pytest`
- Source: [https://github.com/encode/httpx](https://github.com/encode/httpx) at `b5addb64f0161ff6bfe94c124ef76f6a1fba5254`
- Evidence: `tests/models/test_requests.py:4 (test_requests)`, `tests/models/test_url.py:1 (test_url)`, `tests/models/test_whatwg.py:7 (test_whatwg)`

## CRG-037 · pydantic

- Rule: Within `pydantic-core/tests/validators`, functions that already call `v.validate_python` should call `SchemaValidator`.
- 中文：在 `pydantic-core/tests/validators` 范围内，已经调用 `v.validate_python`的函数应调用 `SchemaValidator`。
- Confidence: 0.970; validation: 0.975155
- Support: 323/333; validation: 157/161; lift: 8.111
- Validation quality: Wilson lower bound 0.938; train/validation stability 0.994815
- Project specificity: 1049.020218 (538/4499 in project; 0/8758 elsewhere); absorbed rules: 0
- Scope: `pydantic-core/tests/validators`; consequent: `call:SchemaValidator`
- Source: [https://github.com/pydantic/pydantic](https://github.com/pydantic/pydantic) at `66ea4aff04c2f18cb79b79a4bd6b87db9f85c353`
- Evidence: `pydantic-core/tests/validators/test_bool.py:59 (test_bool_error)`, `pydantic-core/tests/validators/test_bytes.py:13 (test_strict_bytes_validator)`, `pydantic-core/tests/validators/test_bytes.py:25 (test_lax_bytes_validator)`, `pydantic-core/tests/validators/test_bytes.py:60 (test_constrained_bytes_python_bytes)`, `pydantic-core/tests/validators/test_bytes.py:94 (test_union)`

## CRG-038 · pydantic

- Rule: Within `pydantic-core/tests/validators`, functions that already call `exc_info.value.errors` should call `pytest.raises`.
- 中文：在 `pydantic-core/tests/validators` 范围内，已经调用 `exc_info.value.errors`的函数应调用 `pytest.raises`。
- Confidence: 1.000; validation: 1.0
- Support: 141/141; validation: 74/74; lift: 5.010
- Validation quality: Wilson lower bound 0.951; train/validation stability 1.0
- Project specificity: 4.088001 (898/4499 in project; 427/8758 elsewhere); absorbed rules: 0
- Scope: `pydantic-core/tests/validators`; consequent: `call:pytest.raises`
- Source: [https://github.com/pydantic/pydantic](https://github.com/pydantic/pydantic) at `66ea4aff04c2f18cb79b79a4bd6b87db9f85c353`
- Evidence: `pydantic-core/tests/validators/test_bool.py:61 (test_bool_error)`, `pydantic-core/tests/validators/test_bytes.py:36 (test_lax_bytes_validator)`, `pydantic-core/tests/validators/test_bytes.py:101 (test_length_ctx)`, `pydantic-core/tests/validators/test_call.py:49 (test_function_call_arguments)`, `pydantic-core/tests/validators/test_call.py:112 (test_in_union)`

## CRG-039 · pydantic

- Rule: Within `pydantic-core/tests/validators`, functions that already call `core_schema.int_schema` should call `SchemaValidator`.
- 中文：在 `pydantic-core/tests/validators` 范围内，已经调用 `core_schema.int_schema`的函数应调用 `SchemaValidator`。
- Confidence: 0.986; validation: 0.987013
- Support: 141/143; validation: 76/77; lift: 8.245
- Validation quality: Wilson lower bound 0.930; train/validation stability 0.999001
- Project specificity: 1049.020218 (538/4499 in project; 0/8758 elsewhere); absorbed rules: 0
- Scope: `pydantic-core/tests/validators`; consequent: `call:SchemaValidator`
- Source: [https://github.com/pydantic/pydantic](https://github.com/pydantic/pydantic) at `66ea4aff04c2f18cb79b79a4bd6b87db9f85c353`
- Evidence: `pydantic-core/tests/validators/test_definitions_recursive.py:69 (test_nullable_error)`, `pydantic-core/tests/validators/test_definitions_recursive.py:112 (test_list)`, `pydantic-core/tests/validators/test_definitions_recursive.py:153 (test_multiple_intertwined)`, `pydantic-core/tests/validators/test_definitions_recursive.py:206 (test_model_class)`, `pydantic-core/tests/validators/test_definitions_recursive.py:266 (test_outside_parent)`

## CRG-040 · pydantic

- Rule: Within `pydantic`, functions should retain parameter or return type annotations.
- 中文：在 `pydantic` 范围内，函数应保留参数或返回值类型标注。
- Confidence: 0.996; validation: 0.988095
- Support: 481/483; validation: 83/84; lift: 1.766
- Validation quality: Wilson lower bound 0.936; train/validation stability 0.992236
- Project specificity: 0.80501 (2537/4499 in project; 6135/8758 elsewhere); absorbed rules: 15
- Scope: `pydantic`; consequent: `annotation`
- Source: [https://github.com/pydantic/pydantic](https://github.com/pydantic/pydantic) at `66ea4aff04c2f18cb79b79a4bd6b87db9f85c353`
- Evidence: `pydantic/__init__.py:382 (__getattr__)`, `pydantic/__init__.py:403 (__dir__)`, `pydantic/aliases.py:27 (__init__)`, `pydantic/aliases.py:30 (convert_to_aliases)`, `pydantic/aliases.py:38 (search_dict_for_path)`

## CRG-041 · pydantic

- Rule: Within `pydantic/_internal`, functions should retain parameter or return type annotations.
- 中文：在 `pydantic/_internal` 范围内，函数应保留参数或返回值类型标注。
- Confidence: 0.976; validation: 0.989071
- Support: 202/207; validation: 181/183; lift: 1.731
- Validation quality: Wilson lower bound 0.961; train/validation stability 0.986774
- Project specificity: 0.80501 (2537/4499 in project; 6135/8758 elsewhere); absorbed rules: 1
- Scope: `pydantic/_internal`; consequent: `annotation`
- Source: [https://github.com/pydantic/pydantic](https://github.com/pydantic/pydantic) at `66ea4aff04c2f18cb79b79a4bd6b87db9f85c353`
- Evidence: `pydantic/_internal/_config.py:134 (__init__)`, `pydantic/_internal/_config.py:142 (for_model)`, `pydantic/_internal/_config.py:180 (__getattr__)`, `pydantic/_internal/_config.py:189 (core_config)`, `pydantic/_internal/_config.py:224 (__init__)`

## CRG-042 · pydantic

- Rule: Within `tests`, classes whose names contain `model` should inherit `BaseModel`.
- 中文：在 `tests` 范围内，名称包含 `model` 的类应继承 `BaseModel`。
- Confidence: 0.932; validation: 0.78626
- Support: 851/913; validation: 309/393; lift: 1.528
- Validation quality: Wilson lower bound 0.743; train/validation stability 0.854168
- Project specificity: 2.226999 (1709/2802 in project; 312/1141 elsewhere); absorbed rules: 0
- Scope: `tests`; consequent: `base:BaseModel`
- Source: [https://github.com/pydantic/pydantic](https://github.com/pydantic/pydantic) at `66ea4aff04c2f18cb79b79a4bd6b87db9f85c353`
- Evidence: `tests/test_abc.py:10 (Model)`, `tests/test_abc.py:16 (Model)`, `tests/test_abc.py:52 (Model)`, `tests/test_annotated.py:155 (Model)`, `tests/test_annotated.py:160 (AnnotatedModel)`

## CRG-043 · pydantic

- Rule: Within `pydantic-core/tests/validators`, modules that already import `pytest` should import `pydantic_core`.
- 中文：在 `pydantic-core/tests/validators` 范围内，已经导入 `pytest`的模块应导入 `pydantic_core`。
- Confidence: 1.000; validation: 1.0
- Support: 28/28; validation: 14/14; lift: 1.875
- Validation quality: Wilson lower bound 0.785; train/validation stability 1.0
- Project specificity: 125.970126 (112/210 in project; 2/707 elsewhere); absorbed rules: 1
- Scope: `pydantic-core/tests/validators`; consequent: `import:pydantic_core`
- Source: [https://github.com/pydantic/pydantic](https://github.com/pydantic/pydantic) at `66ea4aff04c2f18cb79b79a4bd6b87db9f85c353`
- Evidence: `pydantic-core/tests/validators/test_bool.py:6 (test_bool)`, `pydantic-core/tests/validators/test_bytes.py:6 (test_bytes)`, `pydantic-core/tests/validators/test_call.py:8 (test_call)`, `pydantic-core/tests/validators/test_chain.py:5 (test_chain)`, `pydantic-core/tests/validators/test_complex.py:8 (test_complex)`

## CRG-044 · pydantic

- Rule: Within `pydantic-core/tests/validators`, functions that already call `re.escape` should use the `pytest.mark.parametrize` decorator.
- 中文：在 `pydantic-core/tests/validators` 范围内，已经调用 `re.escape`的函数应使用 `pytest.mark.parametrize` 装饰器。
- Confidence: 0.797; validation: 0.844444
- Support: 55/69; validation: 38/45; lift: 6.741
- Validation quality: Wilson lower bound 0.712; train/validation stability 0.952657
- Project specificity: 1.364925 (532/4499 in project; 759/8758 elsewhere); absorbed rules: 0
- Scope: `pydantic-core/tests/validators`; consequent: `decorator:pytest.mark.parametrize`
- Source: [https://github.com/pydantic/pydantic](https://github.com/pydantic/pydantic) at `66ea4aff04c2f18cb79b79a4bd6b87db9f85c353`
- Evidence: `pydantic-core/tests/validators/test_bool.py:12 (test_bool)`, `pydantic-core/tests/validators/test_bytes.py:48 (test_constrained_bytes_python_bytes)`, `pydantic-core/tests/validators/test_bytes.py:68 (test_constrained_bytes)`, `pydantic-core/tests/validators/test_call.py:17 (test_function_call_arguments)`, `pydantic-core/tests/validators/test_call.py:58 (test_function_args_any)`

## CRG-045 · pydantic

- Rule: Within `pydantic-core/tests/validators`, modules should import `pydantic_core`.
- 中文：在 `pydantic-core/tests/validators` 范围内，模块应导入 `pydantic_core`。
- Confidence: 1.000; validation: 0.933333
- Support: 28/28; validation: 14/15; lift: 1.875
- Validation quality: Wilson lower bound 0.702; train/validation stability 0.933333
- Project specificity: 125.970126 (112/210 in project; 2/707 elsewhere); absorbed rules: 0
- Scope: `pydantic-core/tests/validators`; consequent: `import:pydantic_core`
- Source: [https://github.com/pydantic/pydantic](https://github.com/pydantic/pydantic) at `66ea4aff04c2f18cb79b79a4bd6b87db9f85c353`
- Evidence: `pydantic-core/tests/validators/test_bool.py:6 (test_bool)`, `pydantic-core/tests/validators/test_bytes.py:6 (test_bytes)`, `pydantic-core/tests/validators/test_call.py:8 (test_call)`, `pydantic-core/tests/validators/test_chain.py:5 (test_chain)`, `pydantic-core/tests/validators/test_complex.py:8 (test_complex)`

## CRG-046 · pydantic

- Rule: Within `tests`, modules that already import `pytest` should import `pydantic`.
- 中文：在 `tests` 范围内，已经导入 `pytest`的模块应导入 `pydantic`。
- Confidence: 1.000; validation: 1.0
- Support: 43/43; validation: 15/15; lift: 1.981
- Validation quality: Wilson lower bound 0.796; train/validation stability 1.0
- Project specificity: 3.614589 (106/210 in project; 98/707 elsewhere); absorbed rules: 1
- Scope: `tests`; consequent: `import:pydantic`
- Source: [https://github.com/pydantic/pydantic](https://github.com/pydantic/pydantic) at `66ea4aff04c2f18cb79b79a4bd6b87db9f85c353`
- Evidence: `tests/conftest.py:24 (conftest)`, `tests/test_abc.py:6 (test_abc)`, `tests/test_annotated.py:13 (test_annotated)`, `tests/test_annotation_fast_path.py:9 (test_annotation_fast_path)`, `tests/test_assert_in_validators.py:11 (test_assert_in_validators)`

## CRG-047 · pydantic

- Rule: Within `tests`, classes that already call `ConfigDict` should inherit `BaseModel`.
- 中文：在 `tests` 范围内，已经调用 `ConfigDict`的类应继承 `BaseModel`。
- Confidence: 0.811; validation: 0.765152
- Support: 129/159; validation: 101/132; lift: 1.330
- Validation quality: Wilson lower bound 0.686; train/validation stability 0.953831
- Project specificity: 2.226999 (1709/2802 in project; 312/1141 elsewhere); absorbed rules: 0
- Scope: `tests`; consequent: `base:BaseModel`
- Source: [https://github.com/pydantic/pydantic](https://github.com/pydantic/pydantic) at `66ea4aff04c2f18cb79b79a4bd6b87db9f85c353`
- Evidence: `tests/test_config.py:42 (ModelWithStrictConfig)`, `tests/test_config.py:77 (MyModel)`, `tests/test_config.py:97 (Model)`, `tests/test_config.py:110 (Foo)`, `tests/test_config.py:118 (Foo)`

## CRG-048 · pydantic

- Rule: Within `tests`, functions whose names contain `check` should use the `field_validator` decorator.
- 中文：在 `tests` 范围内，名称包含 `check` 的函数应使用 `field_validator` 装饰器。
- Confidence: 0.902; validation: 0.75
- Support: 46/51; validation: 6/8; lift: 32.463
- Validation quality: Wilson lower bound 0.409; train/validation stability 0.848039
- Project specificity: 245.225505 (125/4499 in project; 0/8758 elsewhere); absorbed rules: 0
- Scope: `tests`; consequent: `decorator:field_validator`
- Source: [https://github.com/pydantic/pydantic](https://github.com/pydantic/pydantic) at `66ea4aff04c2f18cb79b79a4bd6b87db9f85c353`
- Evidence: `tests/test_assert_in_validators.py:27 (check_a)`, `tests/test_config.py:405 (check_foo)`, `tests/test_create_model.py:206 (check_a)`, `tests/test_create_model.py:222 (check_a)`, `tests/test_create_model.py:239 (check_all)`

## CRG-049 · pytest

- Rule: Within `testing`, functions that already call `pytester.makepyfile` should retain parameter or return type annotations.
- 中文：在 `testing` 范围内，已经调用 `pytester.makepyfile`的函数应保留参数或返回值类型标注。
- Confidence: 0.989; validation: 1.0
- Support: 630/637; validation: 228/228; lift: 1.228
- Validation quality: Wilson lower bound 0.983; train/validation stability 0.989011
- Project specificity: 1.356203 (3038/3771 in project; 5634/9486 elsewhere); absorbed rules: 0
- Scope: `testing`; consequent: `annotation`
- Source: [https://github.com/pytest-dev/pytest](https://github.com/pytest-dev/pytest) at `fc9a7ef678f64d17f1c03b619f3842ea1d127e74`
- Evidence: `testing/acceptance_test.py:37 (test_root_conftest_syntax_error)`, `testing/acceptance_test.py:96 (test_config_preparse_plugin_option)`, `testing/acceptance_test.py:114 (test_early_load_setuptools_name)`, `testing/acceptance_test.py:160 (test_assertion_rewrite)`, `testing/acceptance_test.py:172 (test_nested_import_error)`

## CRG-050 · pytest

- Rule: Within `testing`, functions that already call `result.stdout.fnmatch_lines` should call `pytester.runpytest`.
- 中文：在 `testing` 范围内，已经调用 `result.stdout.fnmatch_lines`的函数应调用 `pytester.runpytest`。
- Confidence: 0.826; validation: 0.961783
- Support: 295/357; validation: 151/157; lift: 5.202
- Validation quality: Wilson lower bound 0.919; train/validation stability 0.864548
- Project specificity: 1508.825868 (599/3771 in project; 0/9486 elsewhere); absorbed rules: 0
- Scope: `testing`; consequent: `call:pytester.runpytest`
- Source: [https://github.com/pytest-dev/pytest](https://github.com/pytest-dev/pytest) at `fc9a7ef678f64d17f1c03b619f3842ea1d127e74`
- Evidence: `testing/acceptance_test.py:32 (test_config_error)`, `testing/acceptance_test.py:50 (test_early_hook_error_issue38_1)`, `testing/acceptance_test.py:91 (test_file_not_found_unconfigure_issue143)`, `testing/acceptance_test.py:109 (test_config_preparse_plugin_option)`, `testing/acceptance_test.py:168 (test_assertion_rewrite)`

## CRG-051 · pytest

- Rule: Within `testing`, functions that already call `pytester.runpytest` should retain parameter or return type annotations.
- 中文：在 `testing` 范围内，已经调用 `pytester.runpytest`的函数应保留参数或返回值类型标注。
- Confidence: 0.988; validation: 1.0
- Support: 481/487; validation: 230/230; lift: 1.226
- Validation quality: Wilson lower bound 0.984; train/validation stability 0.98768
- Project specificity: 1.356203 (3038/3771 in project; 5634/9486 elsewhere); absorbed rules: 0
- Scope: `testing`; consequent: `annotation`
- Source: [https://github.com/pytest-dev/pytest](https://github.com/pytest-dev/pytest) at `fc9a7ef678f64d17f1c03b619f3842ea1d127e74`
- Evidence: `testing/acceptance_test.py:30 (test_config_error)`, `testing/acceptance_test.py:37 (test_root_conftest_syntax_error)`, `testing/acceptance_test.py:43 (test_early_hook_error_issue38_1)`, `testing/acceptance_test.py:63 (test_early_hook_configure_error_issue38)`, `testing/acceptance_test.py:77 (test_file_not_found)`

## CRG-052 · pytest

- Rule: Within `src/_pytest`, functions should retain parameter or return type annotations.
- 中文：在 `src/_pytest` 范围内，函数应保留参数或返回值类型标注。
- Confidence: 0.958; validation: 0.932099
- Support: 748/781; validation: 453/486; lift: 1.189
- Validation quality: Wilson lower bound 0.906; train/validation stability 0.974353
- Project specificity: 1.356203 (3038/3771 in project; 5634/9486 elsewhere); absorbed rules: 10
- Scope: `src/_pytest`; consequent: `annotation`
- Source: [https://github.com/pytest-dev/pytest](https://github.com/pytest-dev/pytest) at `fc9a7ef678f64d17f1c03b619f3842ea1d127e74`
- Evidence: `src/_pytest/cacheprovider.py:59 (_make_cachedir)`, `src/_pytest/cacheprovider.py:104 (__init__)`, `src/_pytest/cacheprovider.py:112 (for_config)`, `src/_pytest/cacheprovider.py:124 (clear_cache)`, `src/_pytest/cacheprovider.py:136 (cache_dir_from_config)`

## CRG-053 · pytest

- Rule: Within `testing`, functions should retain parameter or return type annotations.
- 中文：在 `testing` 范围内，函数应保留参数或返回值类型标注。
- Confidence: 0.877; validation: 0.964615
- Support: 1396/1591; validation: 627/650; lift: 1.089
- Validation quality: Wilson lower bound 0.947; train/validation stability 0.912821
- Project specificity: 1.356203 (3038/3771 in project; 5634/9486 elsewhere); absorbed rules: 10
- Scope: `testing`; consequent: `annotation`
- Source: [https://github.com/pytest-dev/pytest](https://github.com/pytest-dev/pytest) at `fc9a7ef678f64d17f1c03b619f3842ea1d127e74`
- Evidence: `testing/acceptance_test.py:22 (prepend_pythonpath)`, `testing/acceptance_test.py:30 (test_config_error)`, `testing/acceptance_test.py:37 (test_root_conftest_syntax_error)`, `testing/acceptance_test.py:43 (test_early_hook_error_issue38_1)`, `testing/acceptance_test.py:63 (test_early_hook_configure_error_issue38)`

## CRG-054 · pytest

- Rule: Within `testing`, functions that already call `result.stdout.fnmatch_lines` should retain parameter or return type annotations.
- 中文：在 `testing` 范围内，已经调用 `result.stdout.fnmatch_lines`的函数应保留参数或返回值类型标注。
- Confidence: 0.983; validation: 1.0
- Support: 351/357; validation: 157/157; lift: 1.220
- Validation quality: Wilson lower bound 0.976; train/validation stability 0.983193
- Project specificity: 1.356203 (3038/3771 in project; 5634/9486 elsewhere); absorbed rules: 0
- Scope: `testing`; consequent: `annotation`
- Source: [https://github.com/pytest-dev/pytest](https://github.com/pytest-dev/pytest) at `fc9a7ef678f64d17f1c03b619f3842ea1d127e74`
- Evidence: `testing/acceptance_test.py:30 (test_config_error)`, `testing/acceptance_test.py:43 (test_early_hook_error_issue38_1)`, `testing/acceptance_test.py:82 (test_file_not_found_unconfigure_issue143)`, `testing/acceptance_test.py:96 (test_config_preparse_plugin_option)`, `testing/acceptance_test.py:160 (test_assertion_rewrite)`

## CRG-055 · pytest

- Rule: Within `src/_pytest`, functions whose names contain `pytest` should retain parameter or return type annotations.
- 中文：在 `src/_pytest` 范围内，名称包含 `pytest` 的函数应保留参数或返回值类型标注。
- Confidence: 1.000; validation: 1.0
- Support: 118/118; validation: 91/91; lift: 1.241
- Validation quality: Wilson lower bound 0.959; train/validation stability 1.0
- Project specificity: 1.356203 (3038/3771 in project; 5634/9486 elsewhere); absorbed rules: 0
- Scope: `src/_pytest`; consequent: `annotation`
- Source: [https://github.com/pytest-dev/pytest](https://github.com/pytest-dev/pytest) at `fc9a7ef678f64d17f1c03b619f3842ea1d127e74`
- Evidence: `src/_pytest/cacheprovider.py:262 (pytest_make_collect_report)`, `src/_pytest/cacheprovider.py:313 (pytest_make_collect_report)`, `src/_pytest/cacheprovider.py:357 (pytest_report_collectionfinish)`, `src/_pytest/cacheprovider.py:362 (pytest_runtest_logreport)`, `src/_pytest/cacheprovider.py:368 (pytest_collectreport)`

## CRG-056 · pytest

- Rule: Within `testing`, functions that already call `result.assert_outcomes` should call `pytester.makepyfile`.
- 中文：在 `testing` 范围内，已经调用 `result.assert_outcomes`的函数应调用 `pytester.makepyfile`。
- Confidence: 0.931; validation: 0.791667
- Support: 81/87; validation: 19/24; lift: 4.601
- Validation quality: Wilson lower bound 0.595; train/validation stability 0.860633
- Project specificity: 1921.238272 (763/3771 in project; 0/9486 elsewhere); absorbed rules: 0
- Scope: `testing`; consequent: `call:pytester.makepyfile`
- Source: [https://github.com/pytest-dev/pytest](https://github.com/pytest-dev/pytest) at `fc9a7ef678f64d17f1c03b619f3842ea1d127e74`
- Evidence: `testing/acceptance_test.py:355 (test_direct_addressing_selects_duplicates)`, `testing/acceptance_test.py:368 (test_direct_addressing_selects_duplicates_1)`, `testing/acceptance_test.py:381 (test_direct_addressing_selects_duplicates_2)`, `testing/acceptance_test.py:559 (test_command_line_args_from_file)`, `testing/acceptance_test.py:1397 (test_error_on_async_function)`

## CRG-057 · pytest

- Rule: Within `testing/python`, functions that already call `result.stdout.fnmatch_lines` should call `pytester.runpytest`.
- 中文：在 `testing/python` 范围内，已经调用 `result.stdout.fnmatch_lines`的函数应调用 `pytester.runpytest`。
- Confidence: 0.961; validation: 0.915663
- Support: 74/77; validation: 76/83; lift: 6.050
- Validation quality: Wilson lower bound 0.836; train/validation stability 0.954624
- Project specificity: 1508.825868 (599/3771 in project; 0/9486 elsewhere); absorbed rules: 0
- Scope: `testing/python`; consequent: `call:pytester.runpytest`
- Source: [https://github.com/pytest-dev/pytest](https://github.com/pytest-dev/pytest) at `fc9a7ef678f64d17f1c03b619f3842ea1d127e74`
- Evidence: `testing/python/collect.py:37 (test_import_duplicate)`, `testing/python/collect.py:90 (test_invalid_test_module_name)`, `testing/python/collect.py:118 (test_show_traceback_import_error)`, `testing/python/collect.py:140 (test_show_traceback_import_error_unicode)`, `testing/python/collect.py:160 (test_class_with_init_warning)`

## CRG-058 · pytest

- Rule: Within `testing`, modules that already import `pytest` should import `_pytest`.
- 中文：在 `testing` 范围内，已经导入 `pytest`的模块应导入 `_pytest`。
- Confidence: 1.000; validation: 0.857143
- Support: 35/35; validation: 12/14; lift: 1.962
- Validation quality: Wilson lower bound 0.601; train/validation stability 0.857143
- Project specificity: 97.324841 (79/155 in project; 3/762 elsewhere); absorbed rules: 1
- Scope: `testing`; consequent: `import:_pytest`
- Source: [https://github.com/pytest-dev/pytest](https://github.com/pytest-dev/pytest) at `fc9a7ef678f64d17f1c03b619f3842ea1d127e74`
- Evidence: `testing/acceptance_test.py:15 (acceptance_test)`, `testing/conftest.py:11 (conftest)`, `testing/deprecated_test.py:7 (deprecated_test)`, `testing/test_argcomplete.py:8 (test_argcomplete)`, `testing/test_assertrewrite.py:26 (test_assertrewrite)`

## CRG-059 · pytest

- Rule: Within `testing`, modules should import `_pytest`.
- 中文：在 `testing` 范围内，模块应导入 `_pytest`。
- Confidence: 0.974; validation: 0.857143
- Support: 37/38; validation: 12/14; lift: 1.910
- Validation quality: Wilson lower bound 0.601; train/validation stability 0.883459
- Project specificity: 97.324841 (79/155 in project; 3/762 elsewhere); absorbed rules: 0
- Scope: `testing`; consequent: `import:_pytest`
- Source: [https://github.com/pytest-dev/pytest](https://github.com/pytest-dev/pytest) at `fc9a7ef678f64d17f1c03b619f3842ea1d127e74`
- Evidence: `testing/acceptance_test.py:15 (acceptance_test)`, `testing/conftest.py:11 (conftest)`, `testing/deprecated_test.py:7 (deprecated_test)`, `testing/test_argcomplete.py:8 (test_argcomplete)`, `testing/test_assertrewrite.py:26 (test_assertrewrite)`

## CRG-060 · pytest

- Rule: Within `testing`, modules should import `pytest`.
- 中文：在 `testing` 范围内，模块应导入 `pytest`。
- Confidence: 0.921; validation: 1.0
- Support: 35/38; validation: 14/14; lift: 1.929
- Validation quality: Wilson lower bound 0.785; train/validation stability 0.921053
- Project specificity: 1.028079 (74/155 in project; 354/762 elsewhere); absorbed rules: 0
- Scope: `testing`; consequent: `import:pytest`
- Source: [https://github.com/pytest-dev/pytest](https://github.com/pytest-dev/pytest) at `fc9a7ef678f64d17f1c03b619f3842ea1d127e74`
- Evidence: `testing/acceptance_test.py:19 (acceptance_test)`, `testing/conftest.py:13 (conftest)`, `testing/deprecated_test.py:11 (deprecated_test)`, `testing/test_argcomplete.py:9 (test_argcomplete)`, `testing/test_assertrewrite.py:41 (test_assertrewrite)`

## CRG-061 · requests

- Rule: Within `src/requests`, functions should retain parameter or return type annotations.
- 中文：在 `src/requests` 范围内，函数应保留参数或返回值类型标注。
- Confidence: 1.000; validation: 0.988889; history +1/-0
- Support: 121/121; validation: 89/90; lift: 1.537
- Validation quality: Wilson lower bound 0.940; train/validation stability 0.988889
- Project specificity: 0.991995 (121/186 in project; 8551/13071 elsewhere); absorbed rules: 6
- Scope: `src/requests`; consequent: `annotation`
- Source: [https://github.com/psf/requests](https://github.com/psf/requests) at `3c7baaa05ab4aa49cc819ce3a819d260de19c157`
- Evidence: `src/requests/__init__.py:60 (check_compatibility)`, `src/requests/__init__.py:99 (_check_cryptography)`, `src/requests/adapters.py:66 (SOCKSProxyManager)`, `src/requests/adapters.py:85 (_urllib3_request_context)`, `src/requests/adapters.py:125 (__init__)`
