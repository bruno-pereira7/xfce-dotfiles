"""Indicador de ações do Xfwm4. Cria uma única janela sem foco ou entrada."""
from gi.repository import Gtk,Gdk,GLib,Wnck
import cairo

class Aviso:
    def __init__(self,screen):
        self.screen=screen
        self.popup=None
        self.timer=None
        self.ready=False
        self.known=set()
        for w in screen.get_windows(): self.observe(screen,w)
        screen.connect('window-opened',self.observe)
        screen.connect('window-closed',self.closed)
        screen.connect('active-workspace-changed',self.workspace)
        GLib.timeout_add(1200,self.enable)

    def enable(self):
        self.ready=True
        return False

    def workspace(self,screen,previous):
        ws=screen.get_active_workspace()
        if ws: self.show('Área  '+str(ws.get_number()+1)+'  /  '+str(screen.get_workspace_count()))

    def moved(self,w):
        ws=w.get_workspace()
        if ws and w.get_xid() in self.known and ws!=self.screen.get_active_workspace():
            self.show('Janela  →  Área '+str(ws.get_number()+1))

    def observe(self,screen,w):
        if w.get_window_type()!=Wnck.WindowType.NORMAL or w.is_skip_tasklist(): return
        self.known.add(w.get_xid())
        w.connect('state-changed',self.state)
        w.connect('workspace-changed',self.moved)
        group=w.get_class_group()
        label=group.get_name() if group else None
        if w.is_on_workspace(screen.get_active_workspace()):
            self.show((label or 'Abrir janela')[:32])

    def closed(self,screen,w):
        if w.get_xid() in self.known:
            self.known.remove(w.get_xid())
            self.show('Janela fechada')

    def state(self,w,changed,current):
        flag=Wnck.WindowState
        if not w.is_on_workspace(self.screen.get_active_workspace()): return
        for mask,on,off in ((flag.FULLSCREEN,'Tela cheia','Sair da tela cheia'),
                            (flag.MINIMIZED,'Minimizar','Restaurar'),
                            (flag.MAXIMIZED_VERTICALLY,'Maximizar','Restaurar')):
            if changed & mask:
                self.show(on if current & mask else off)
                break

    def show(self,text):
        if not self.ready or not Gtk.Settings.get_default().get_property('gtk-enable-animations'): return
        if not self.popup:
            self.popup=Gtk.Window(type=Gtk.WindowType.POPUP)
            self.popup.set_accept_focus(False)
            self.popup.set_focus_on_map(False)
            self.popup.set_type_hint(Gdk.WindowTypeHint.NOTIFICATION)
            self.popup.set_resizable(False)
            self.popup.set_name('xf43aviso')
            self.label=Gtk.Label()
            self.popup.add(self.label)
            css=Gtk.CssProvider()
            css.load_from_data(b'#xf43aviso {background-color:@theme_bg_color; color:@theme_selected_bg_color; border:1px solid @theme_selected_bg_color; padding:9px 22px; font-weight:bold;}')
            self.popup.get_style_context().add_provider(css,800)
            self.popup.realize()
            self.popup.get_window().input_shape_combine_region(cairo.Region(),0,0)
        if self.timer: GLib.source_remove(self.timer)
        self.label.set_text(text)
        self.label.show()
        display=self.popup.get_display()
        _,x,y=display.get_default_seat().get_pointer().get_position()
        a=display.get_monitor_at_point(x,y).get_workarea()
        width=self.popup.get_preferred_size()[1].width
        left=a.x+(a.width-width)//2
        top=a.y+a.height-98
        self.popup.move(left,top+12)
        self.popup.set_opacity(0)
        self.popup.show()
        start=GLib.get_monotonic_time()
        def tick():
            t=(GLib.get_monotonic_time()-start)/1000
            if t>=610:
                self.popup.hide()
                self.timer=None
                return False
            k=min(1,t/120,(610-t)/150)
            self.popup.set_opacity(k)
            self.popup.move(left,top+round(12*(1-k)**2))
            return True
        self.timer=GLib.timeout_add(16,tick)
