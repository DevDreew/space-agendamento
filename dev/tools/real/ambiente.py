# Caminhos que mudam de um computador para outro (Linux, Windows e Mac). Todo roteiro começa com: from ambiente import *
import os,pathlib,shutil,tempfile
_AQUI=pathlib.Path(__file__).resolve().parent
CHROME=next((c for c in [os.environ.get('CHROME_BIN'),shutil.which('google-chrome'),'/usr/bin/google-chrome','C:/Program Files/Google/Chrome/Application/chrome.exe','C:/Program Files (x86)/Google/Chrome/Application/chrome.exe','/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'] if c and pathlib.Path(c).exists()),None)
TMP=(pathlib.Path(tempfile.gettempdir())/'dreew-testes').as_posix()
for _p in ('','aud','ux','man'):pathlib.Path(TMP,_p).mkdir(parents=True,exist_ok=True)
(_AQUI.parent/'s').mkdir(exist_ok=True)
LEAFLET=(_AQUI.parent/'node_modules/leaflet/dist').as_posix()+'/'
TILE=TMP+'/tile.png'
if not pathlib.Path(TILE).exists():
    import base64
    pathlib.Path(TILE).write_bytes(base64.b64decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mN88P79fwAJeQPnGk5g6wAAAABJRU5ErkJggg=='))
__all__=['CHROME','TMP','LEAFLET','TILE']
