from unittest.mock import Mock,patch
import gi
gi.require_version('Wnck','3.0')
from gi.repository import Wnck
import mosaico as m, carrossel as c, miniaturas as t
m.Wnck=Wnck
manager=m.Manager.__new__(m.Manager)
manager.pending=None
with patch.object(m.GLib,'timeout_add',return_value=11) as timer:
    manager.state_changed(None,Wnck.WindowState.URGENT,0)
    manager.actions_changed(None,Wnck.WindowActions.CLOSE,0)
    timer.assert_not_called()
    manager.state_changed(None,Wnck.WindowState.MINIMIZED,0)
    manager.actions_changed(None,Wnck.WindowActions.RESIZE,0)
    timer.assert_called_once_with(65,manager.arrange)
with patch('subprocess.run') as run:
    run.return_value.returncode=1
    assert not m.forward('right')
    run.return_value.returncode=0
    assert m.forward('left')
for n in range(1,25):
    rects=m.layout(n,8,11,1904,1058)
    assert len(rects)==n and all(w>0 and h>0 for x,y,w,h in rects)
paths,images,missing=c.catalog()
assert not missing
assert images==[t.preview(p).as_uri() for p in paths]
print(len(paths),'imagens, atalhos simulados, eventos e layouts OK')
