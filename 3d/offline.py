"""Bundle the game and its researcher into a single offline HTML file."""
from pathlib import Path
from base64 import b64encode
import sys
folder=Path(__file__).parent
page=(folder/'index.html').read_text(encoding='utf8')
asset=b64encode((folder/'models/forscher.glb').read_bytes()).decode('ascii')
marker='/* embedded model */ ""'
assert page.count(marker)==1
result=page.replace(marker,'"'+asset+'"')
if '--forscher' in sys.argv:
    result=result.replace('location.hash==="#forscher"', 'location.hash!=="#spiel"')
Path('Stoffmon-Forscher-V5.html').write_text(result,encoding='utf8')
