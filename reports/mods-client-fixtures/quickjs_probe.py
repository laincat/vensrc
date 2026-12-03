from pathlib import Path
import os, ctypes as C, json, hashlib

p = Path(".regression")
profiles = json.loads(Path("monitor/clients.json").read_text())["profiles"]
for name, profile in profiles.items():
    dll = next((p / name / "app").rglob("flutter_qjs_plugin.dll")).resolve()
    init = next((p / name / "app").rglob("init.js")).read_bytes()
    with os.add_dll_directory(str(dll.parent)):
        d = C.CDLL(str(dll))
        ptr = C.c_void_p
        string = C.c_char_p

        def bind(name, result, *args):
            f = getattr(d, name)
            f.restype = result
            f.argtypes = args
            return f

        runtime = bind("jsNewRuntime", ptr, ptr, C.c_int64)(None, 5000)
        for key, cls in [("hot_manga", "HotManga"), ("wnacg", "Wnacg")]:
            for label, file in [
                ("old", p / (key + ".old.js")),
                ("candidate", Path("sources") / (key + ".js")),
            ]:
                ctx = bind("jsNewContext", ptr, ptr)(runtime)

                def evaluate(code):
                    val = bind("jsEval", ptr, ptr, string, C.c_size_t, string, C.c_int)(
                        ctx, code, len(code), b"probe.js", 0
                    )
                    error = bind("jsIsException", C.c_int, ptr)(val)
                    free = bind("jsFreeValue", None, ptr, ptr, C.c_int)
                    if error:
                        free(ctx, val, 1)
                        val = bind("jsGetException", ptr, ptr)(ctx)
                    text = bind("jsToCString", ptr, ptr, ptr)(ctx, val)
                    result = C.string_at(text).decode()
                    bind("jsFreeCString", None, ptr, ptr)(ctx, text)
                    free(ctx, val, 1)
                    if error:
                        raise ValueError(result)
                    return result

                evaluate(init)
                evaluate(file.read_bytes())
                evaluate(f"var s=new {cls}()".encode())
                sample = (
                    "s._comic({path_word:'regression-17',name:'sample'}).id"
                    if key == "hot_manga"
                    else "s._imageUrl('//example.invalid/17.jpg')"
                )
                result = json.loads(
                    evaluate(f"JSON.stringify([s.key,s.version,{sample}])".encode())
                )
                assert result == [
                    key,
                    "1.0.1" if key == "hot_manga" else "1.4.2",
                    "regression-17"
                    if key == "hot_manga"
                    else "https://example.invalid/17.jpg",
                ]
                print(
                    name,
                    label,
                    hashlib.sha256(file.read_bytes()).hexdigest(),
                    result,
                    flush=True,
                )
                bind("jsFreeContext", None, ptr)(ctx)
        bind("jsFreeRuntime", None, ptr)(runtime)
