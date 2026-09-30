# Erzeugt aus der Artifact-Quelle (ohne <html>/<head>/<body>) eine eigenständige HTML-Datei.
# Aufruf: python3 tools/wrap.py src/stoffmon.html index.html [extra_head]
import sys
src_path, out_path = sys.argv[1], sys.argv[2]
extra = sys.argv[3] if len(sys.argv) > 3 else ''
src = open(src_path, encoding='utf-8').read()
i = src.index('<canvas id="world"')
head, body = src[:i], src[i:]
open(out_path, 'w', encoding='utf-8').write(
    '<!DOCTYPE html>\n<html lang="de">\n<head>\n<meta charset="utf-8">\n'
    '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n'
    + head + extra + '</head>\n<body>\n' + body + '\n</body>\n</html>\n')
