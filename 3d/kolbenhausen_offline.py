"""Bundle Kolbenhausen for file URLs. Use --atomaxis, --energeonis, --omniversum, --verdigris, --prismara, --kryolith, --hilde, --bea, --karl, --lina, --bodo, --vito, --waechter, --home, --oma, --labor, --flaumi, --frosti, --voltaro, --zitrolli, --laugo, --brocki, --magnetix, --flammi, --tropfi or --kolbe for the model viewer."""
from pathlib import Path
from base64 import b64encode
import sys
folder=Path(__file__).parent
outfit=(folder/'outfit.js').read_text(encoding='utf8')
page=(folder/'kolbenhausen.html').read_text(encoding='utf8')
page=page.replace('<script src="./outfit.js"></script>', '<script>'+outfit+'</script>')
for key,name in [('atomaxis','legende_atomaxis'),('energeonis','legende_energeonis')]+[(key,key) for key in ['omniversum','verdigris','prismara','kryolith']]+[('hilde', 'hilde'), ('bea', 'bea'), ('karl', 'karl'), ('lina', 'lina'), ('bodo', 'bodo'), ('vito', 'vito'), ('waechter', 'waechter')]+[('model','forscher'),('kolbe','kolbe'),('tropfi','tropfi'),('flammi','flammi'),('magnetix','magnetix_ungewoehnlich'),('brocki','brocki'),('frosti','frosti_ungewoehnlich'),('voltaro','voltaro_ungewoehnlich'),('zitrolli','zitrolli_selten'),('laugo','laugo_selten'),('flaumi','flaumi_selten')]:
    data=b64encode((folder/f'models/{name}.glb').read_bytes()).decode('ascii')
    marker=f'/* embedded {key} */ ""'
    assert page.count(marker)==1
    page=page.replace(marker,'"'+data+'"')
focus=next((m for m in ['atomaxis','energeonis','omniversum','verdigris','prismara','kryolith','hilde', 'bea', 'karl', 'lina', 'bodo', 'vito', 'waechter']+['home','oma','labor','flaumi','frosti','voltaro','zitrolli','laugo','brocki','magnetix','flammi','tropfi','kolbe'] if '--'+m in sys.argv),None)
if focus:
    page=page.replace('async function openExpedition(){',"async function openExpedition(){ if(!location.hash)location.hash='"+focus+"';")
title='Zuhause' if focus=='home' else 'Oma' if focus=='oma' else focus.capitalize() if focus and focus!='kolbe' else ('Prof-Kolbe' if focus else 'Dorf')
Path(f'Kolbenhausen-{title}.html').write_text(page,encoding='utf8')
