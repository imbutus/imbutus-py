import sys
from . import Imbutus, save_key, config_path

USAGE = """imbutus — client for imbutus.com (default base URL)

  imbutus login <api-key>            save the key to %s (mode 600)
  imbutus models                     list model ids
  imbutus chat "<text>" [--model M]  chat with a model""" % config_path()


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    if not args or args[0] in ("-h", "--help", "help"):
        print(USAGE)
        return 0
    cmd, rest = args[0], args[1:]
    if cmd == "login":
        if not rest:
            print("usage: imbutus login <api-key>", file=sys.stderr)
            return 1
        print("saved " + save_key(rest[0]))
        return 0
    client = Imbutus()
    if cmd == "models":
        for m in client.models().get("data", []):
            print(m["id"])
        return 0
    if cmd == "chat":
        model, text = "imbutus/deepseek-v4.1-flash-slow-1214-abliterated", []
        i = 0
        while i < len(rest):
            if rest[i] == "--model":
                i += 1
                model = rest[i] if i < len(rest) else model
            else:
                text.append(rest[i])
            i += 1
        out = client.chat(" ".join(text), model=model)
        print((out.get("choices") or [{}])[0].get("message", {}).get("content", out))
        return 0
    print("unknown command: " + cmd, file=sys.stderr)
    return 1
