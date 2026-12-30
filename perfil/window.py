import gi,sys,subprocess,fcntl,os
from pathlib import Path
gi.require_version('Gtk','3.0')
gi.require_version('Wnck','3.0')
gi.require_version('GdkX11','3.0')
from gi.repository import Gtk,Wnck,Gdk,GdkX11,GLib

def opacity(w):
    xid=w.get_xid()
    runtime=Path(os.environ.get('XDG_RUNTIME_DIR',Path.home()/'.cache'))
    lock=(runtime/f'xf43-opacity-{xid}.lock').open('w')
    fcntl.flock(lock,fcntl.LOCK_EX)
    cmd=['xprop','-id',str(xid)]
    prop='_NET_WM_WINDOW_OPACITY'
    old=subprocess.check_output(cmd+[prop],text=True)
    reset='=' in old
    start=int(old.split('=')[-1].strip(),0)/4294967295 if reset else 1.
    target=1. if reset else .85
    display=Gdk.Display.get_default()
    window=GdkX11.X11Window.foreign_new_for_display(display,xid)
    if not window: return
    if Gtk.Settings.get_default().get_property('gtk-enable-animations') and Gdk.Screen.get_default().is_composited():
        loop=GLib.MainLoop()
        begin=GLib.get_monotonic_time()
        def frame():
            t=min(1,(GLib.get_monotonic_time()-begin)/155000)
            if t>=1 or window.is_destroyed():
                loop.quit()
                return False
            window.set_opacity(start+(target-start)*t*t*(3-2*t))
            display.flush()
            return True
        GLib.timeout_add(16,frame)
        loop.run()
    if not window.is_destroyed():
        subprocess.run(cmd+(['-remove',prop] if reset else ['-f',prop,'32c','-set',prop,'3650722201']))

if __name__=='__main__':
    s=Wnck.Screen.get_default()
    s.force_update()
    w=s.get_active_window()
    if w and w.get_window_type()==Wnck.WindowType.NORMAL and sys.argv[-1]=='opacity':
        opacity(w)
