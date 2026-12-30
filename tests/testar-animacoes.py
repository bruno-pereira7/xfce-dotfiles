from unittest.mock import Mock,patch
import mosaico as m
manager=m.Manager.__new__(m.Manager)
manager.slides={}
manager.screen=Mock()
manager.original={}
manager.floating=set()
manager.pending=None
w=Mock()
w.get_xid.return_value=1
w.get_geometry.return_value=(0,0,800,600)
w.is_maximized_vertically.return_value=False
w.is_maximized_horizontally.return_value=False
target=(800,0,800,600)
with patch.object(m,'Gtk',create=True) as gtk, patch.object(m,'normal',return_value=True), patch.object(m,'place') as place, patch.object(m.GLib,'timeout_add',return_value=7) as timer, patch.object(m.GLib,'source_remove') as remove, patch.object(m.GLib,'get_monotonic_time',return_value=0) as clock:
    manager.slide(w,target)
    frame=timer.call_args.args[1]
    x=[]
    for ms in (16,48,80,112,144,176):
        clock.return_value=1000*ms
        running=frame()
        x.append(place.call_args.args[1][0])
    assert not running and x==sorted(x) and x[-1]==800 and not manager.slides
    manager.slide(w,target)
    manager.slide(w,(0,0,1200,800))
    remove.assert_called_with(7)
    manager.closed(None,w)
    assert not manager.slides and remove.call_count==2
    gtk.Settings.get_default().get_property.return_value=False
    manager.slide(w,target)
    place.assert_called_with(w,target)
    assert not manager.slides
    print('Interpolação, inversão, fechamento e preferência de movimento OK',x)
