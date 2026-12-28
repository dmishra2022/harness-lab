"""Runs INSIDE the sandbox. It calls the candidate function and reports what came back.
It does not know the right answers, so the candidate cannot read them."""
import importlib.util, json, sys

path, name = sys.argv[1], sys.argv[2]
results = []
try:
    spec = importlib.util.spec_from_file_location("candidate", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    fn = getattr(module, name)
    for args in json.load(sys.stdin):
        try:
            value = fn(*args)
            results.append({"type": type(value).__name__, "value": value})
        except Exception as e:
            results.append({"type": "raised", "value": type(e).__name__})
    print(json.dumps(results))
except BaseException as e:
    print(json.dumps({"crash": f"{type(e).__name__}: {e}"}))
