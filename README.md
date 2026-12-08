# Exhibit Collection Links

A museum editor can generate and reopen a saved collection link. The synthetic example reopens the “Зимний сад” section, restores both pottery and glass filters, and reopens the results anchor.

[Run and verify the demo](#run-and-verify-the-demo)

## Run and verify the demo

Verified on Linux with CPython 3.12.3, pip 24.0, and setuptools 80.9.0. The build interpreter needs setuptools 68 or newer.

Start in the checkout root in Bash. Install a wheel into a temporary environment and run the demo from outside the checkout.

```bash
PROJECT="$(pwd)"
RUN_DIR="$(mktemp -d)"
python3.12 -m pip wheel --no-build-isolation --no-deps --wheel-dir "$RUN_DIR" .
python3.12 -m venv "$RUN_DIR/venv"
. "$RUN_DIR/venv/bin/activate"
python -m pip install --no-index --no-deps "$RUN_DIR"/*.whl
cd "$RUN_DIR"
```

```bash
LINK="$(exhibit-collection-links build 'Зимний сад' pottery glass)"
printf '%s
' "$LINK"
exhibit-collection-links open "$LINK" --catalog "$PROJECT/examples/catalog.json"
python "$PROJECT/tests/test_cli.py"
```

## Engineering decision

Repeated query values disappear when decoded into a single-value dictionary. Encode each topic separately and restore the whole list before looking up the selected section. The demo returns Winter Vase and Frosted Bowl from Зимний сад.

See the [implementation](src/exhibit_collection_links.py) and the [regression tests](tests/test_cli.py).

## Run the tests

Run the full suite from the same temporary directory with its environment active.

```bash
python -m unittest discover -s "$PROJECT/tests" -v
```
