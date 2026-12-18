"""Bundle Kolbenhausen for file URLs. Use --tropfi or --kolbe for the model viewer."""
from pathlib import Path
from base64 import b64encode
import sys
folder=Path(__file__).parent
page=(folder/'kolbenhausen.html').read_text(encoding='utf8')
for key,name in [('model','forscher'),('kolbe','kolbe'),('tropfi','tropfi')]:
    data=b64encode((folder/f'models/{name}.glb').read_bytes()).decode('ascii')
    marker=f'/* embedded {key} */ ""'
    assert page.count(marker)==1
    page=page.replace(marker,'"'+data+'"')
if '--tropfi' in sys.argv:
    page=page.replace('async function openExpedition(){',"async function openExpedition(){ if(!location.hash)location.hash='tropfi';")
elif '--kolbe' in sys.argv:
    page=page.replace('async function openExpedition(){',"""async function openExpedition(){
 if(!location.hash)location.hash='kolbe';""")
Path('Kolbenhausen-Tropfi.html' if '--tropfi' in sys.argv else 'Kolbenhausen-Prof-Kolbe.html').write_text(page,encoding='utf8')
