"""Organização de janelas por área de trabalho no Xfwm4."""
import sys

# Encaminha atalhos à instância já aberta sem inicializar o GTK no cliente.
def forward(mode):
    import subprocess
    cmd=['gdbus','call','--session','--dest','local.xfce43.Mosaico',
         '--object-path','/local/xfce43/Mosaico','--method']
    try:
        # Antes do primeiro login a versão anterior ainda pode estar em execução.
        if subprocess.run(cmd+['org.gtk.Actions.Describe',mode],capture_output=True).returncode:
            return False
        return subprocess.run(cmd+['org.gtk.Actions.Activate',mode,'[]','{}'],
                              capture_output=True).returncode==0
    except FileNotFoundError:
        return False

if __name__=='__main__' and sys.argv[-1] in ('left','right','toggle') and forward(sys.argv[-1]):
    sys.exit(0)
import gi
from gi.repository import Gio, GLib

def init_graphics():
    global Gdk, Wnck
    gi.require_version('Gtk','3.0')
    gi.require_version('Wnck','3.0')
    from gi.repository import Gtk, Gdk, Wnck
    Gtk.init([])

def layout(n,x,y,w,h):
    if n<1: return []
    if n==1: return [(x,y,max(1,w),max(1,h))]
    # Divisão sucessiva pelo lado maior, equilibrada para grupos grandes.
    a=1 if n<=4 else n//2
    if w>=h:
        left=(w-8)//2
        return layout(a,x,y,left,h)+layout(n-a,x+left+8,y,w-left-8,h)
    top=(h-8)//2
    return layout(a,x,y,w,top)+layout(n-a,x,y+top+8,w,h-top-8)

def place(win,rect):
    if tuple(win.get_geometry())!=rect:
        win.set_geometry(Wnck.WindowGravity.CURRENT,Wnck.WindowMoveResizeMask(15),*rect)

def normal(w):
    return (w and w.get_window_type()==Wnck.WindowType.NORMAL and
            not (w.get_transient() or w.is_pinned() or w.is_skip_tasklist()
                 or w.is_above() or w.is_fullscreen() or w.is_shaded() or w.is_minimized())
            and w.get_actions() & Wnck.WindowActions.RESIZE)

class Manager:
    def __init__(self):
        self.pending=None
        self.slides={}
        self.floating=set()
        self.original={}
        self.display=Gdk.Display.get_default()
        self.screen=Wnck.Screen.get_default()
        self.screen.force_update()
        from aviso import Aviso
        self.aviso=Aviso(self.screen)
        self.screen.connect('window-opened',self.watch)
        self.screen.connect('window-closed',self.closed)
        self.screen.connect('active-workspace-changed',self.schedule)
        self.screen.connect('window-manager-changed',self.schedule)
        self.display.get_default_screen().connect('monitors-changed',self.schedule)
        for w in self.screen.get_windows(): self.watch(self.screen,w)
        self.schedule()

    def watch(self,screen,w):
        w.connect('state-changed',self.state_changed)
        w.connect('actions-changed',self.actions_changed)
        for signal in ('workspace-changed','type-changed'):
            w.connect(signal,self.schedule)
        self.schedule()

    def state_changed(self,w,changed,state):
        flags=Wnck.WindowState
        if changed & (flags.MINIMIZED | flags.MAXIMIZED_HORIZONTALLY |
                      flags.MAXIMIZED_VERTICALLY | flags.SHADED | flags.SKIP_TASKLIST |
                      flags.STICKY | flags.FULLSCREEN | flags.ABOVE):
            self.schedule()

    def actions_changed(self,w,changed,actions):
        if changed & Wnck.WindowActions.RESIZE:
            self.schedule()

    def closed(self,screen,w):
        self.cancel(w)
        self.original.pop(w.get_xid(),None)
        self.floating.discard(w.get_xid())
        self.schedule()

    def schedule(self,*args):
        if not self.pending: self.pending=GLib.timeout_add(65,self.arrange)

    def area(self,w):
        x,y,width,height=w.get_geometry()
        return self.display.get_monitor_at_point(x+width//2,y+height//2).get_workarea()

    def cancel(self,w):
        slide=self.slides.pop(w.get_xid(),None)
        if slide: GLib.source_remove(slide[0])

    def slide(self,w,target):
        key=w.get_xid()
        self.cancel(w)
        start=tuple(w.get_geometry())
        if start==target: return
        if not Gtk.Settings.get_default().get_property('gtk-enable-animations'):
            place(w,target)
            return
        begin=GLib.get_monotonic_time()
        duration=165000 if start[2:]==target[2:] else 190000
        restoring=w.is_maximized_vertically() or w.is_maximized_horizontally()
        def frame():
            nonlocal restoring,begin
            if restoring:
                if w.is_maximized_vertically() or w.is_maximized_horizontally():
                    if GLib.get_monotonic_time()-begin<250000: return True
                restoring=False
                begin=GLib.get_monotonic_time()
            if (not normal(w) or w.is_maximized_vertically() or w.is_maximized_horizontally()
                    or not w.is_on_workspace(self.screen.get_active_workspace())):
                self.slides.pop(key,None)
                return False
            t=min(1,(GLib.get_monotonic_time()-begin)/duration)
            # Curva cúbica com saída suave, sem ultrapassar as margens.
            k=1-(1-t)**3
            place(w,tuple(round(a+(b-a)*k) for a,b in zip(start,target)))
            if t>=1:
                self.slides.pop(key,None)
                return False
            return True
        self.slides[key]=(GLib.timeout_add(16,frame),target)

    def arrange(self,animate_key=None):
        self.pending=None
        if (self.screen.get_window_manager_name() or '').lower()!='xfwm4': return
        ws=self.screen.get_active_workspace()
        if not ws: return
        groups={}
        for w in self.screen.get_windows():
            if not normal(w) or not w.is_on_workspace(ws) or w.get_xid() in self.floating: continue
            if w.is_maximized_vertically() or w.is_maximized_horizontally(): continue
            a=self.area(w)
            groups.setdefault((a.x+8,a.y+11,a.width-16,a.height-22),[]).append(w)
        for rect,wins in groups.items():
            wins.sort(key=lambda w:w.get_sort_order())
            for w,target in zip(wins,layout(len(wins),*rect)):
                self.original.setdefault(w.get_xid(),tuple(w.get_geometry()))
                key=w.get_xid()
                if key==animate_key:
                    self.slide(w,target)
                elif key not in self.slides or self.slides[key][1]!=target:
                    self.cancel(w)
                    place(w,target)

    def command(self,mode):
        self.screen.force_update()
        w=self.screen.get_active_window()
        if not normal(w): return
        key=w.get_xid()
        self.cancel(w)
        if mode=='toggle' and key in self.floating:
            self.floating.remove(key)
            w.unmaximize()
            if self.pending:
                GLib.source_remove(self.pending)
            self.arrange(animate_key=key)
        else:
            self.floating.add(key)
            self.original.setdefault(key,tuple(w.get_geometry()))
            w.unmaximize()
            a=self.area(w)
            if mode=='toggle':
                target=(a.x+a.width*15//100,a.y+a.height*12//100,a.width*7//10,a.height*76//100)
            else:
                target=layout(2,a.x+8,a.y+11,a.width-16,a.height-22)[int(mode=='right')]
            self.slide(w,target)
        self.schedule()

    def restore(self):
        for timer,_ in self.slides.values(): GLib.source_remove(timer)
        self.slides.clear()
        for w in self.screen.get_windows():
            if w.get_xid() in self.original and normal(w) and not w.is_maximized():
                place(w,self.original[w.get_xid()])
        self.display.sync()

def handle(app,cli):
    mode=cli.get_arguments()[-1]
    if mode=='stop':
        if hasattr(app,'manager'): app.manager.restore()
        app.quit()
        return 0
    if not hasattr(app,'manager'):
        init_graphics()
        app.manager=Manager()
        app.hold()
    if mode in ('toggle','left','right'): app.manager.command(mode)
    return 0

if __name__=='__main__':
    app=Gio.Application(application_id='local.xfce43.Mosaico',flags=Gio.ApplicationFlags.HANDLES_COMMAND_LINE)
    for mode in ('left','right','toggle'):
        action=Gio.SimpleAction.new(mode,None)
        action.connect('activate',lambda action,param:app.manager.command(action.get_name()))
        app.add_action(action)
    app.connect('command-line',handle)
    sys.exit(app.run(sys.argv))
