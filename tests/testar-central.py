import tempfile, os, subprocess as sp, shutil
from pathlib import Path
from unittest.mock import patch
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"perfil"))
import central as c
def run(d,*args):
    sp.run(['git','-C',d,'-c','user.name=Teste','-c','user.email=test@example.org','-c','protocol.file.allow=always',*args],check=True)
with tempfile.TemporaryDirectory() as tmp:
    d=Path(tmp)
    c.repo=d/'cache/repo'
    c.cache=c.repo.parent
    c.folder=d/'out'
    c.folder.mkdir()
    sub=d/'sub'
    central=d/'origem'
    for p in [sub,central]:
        p.mkdir()
        run(p,'init','-q','-b','main')
    a,b=list(Path('docs').glob('*.jpg'))[:2]
    shutil.copy(a,sub/'a.jpg')
    shutil.copy(a,sub/'b.jpg')
    shutil.copy(b,c.folder/'a.jpg')
    run(sub,'add','.')
    run(sub,'commit','-qm','sub')
    run(central,'submodule','add','-q',sub.as_uri(),'colecao')
    run(central,'commit','-qm','central')
    c.URL=central.as_uri()
    def git(*args):
        return sp.check_output(['git','-C',c.repo,*args],env=dict(os.environ,GIT_ALLOW_PROTOCOL='file'))
    with patch.object(c,'git',git),patch.object(c,'build'):
        c.sync()
        c.sync()
        assert len(list(c.folder.iterdir()))==2
        assert c.digest(c.folder/'a.jpg')==c.digest(b)
        shutil.copy(list(Path('docs').glob('*.jpg'))[2],central/'nova.jpg')
        run(central,'add','.')
        run(central,'commit','-qm','update')
        c.sync()
        assert len(list(c.folder.iterdir()))==3
