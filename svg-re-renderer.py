#!/usr/bin/env python3

import io
import os
import sys
import math
import argparse

import wx
import wx.lib.wxcairo as wxcairo
import wx.svg

DEF_WIDTH=800
DEF_HEIGHT=600
ROT_SCALE=100
SCROLL_RATE=10

class RenderPane(wx.ScrolledCanvas):
    def __init__(self, parent, initial_scale):
        wx.ScrolledCanvas.__init__(self, parent, style=wx.BORDER_SIMPLE)

        self.img = None
        self.scale = initial_scale

        self.Bind(wx.EVT_KEY_DOWN, self.on_key_event)
        self.Bind(wx.EVT_KEY_UP, self.on_key_event)
        self.Bind(wx.EVT_CHAR, self.on_key_event)
        self.Bind(wx.EVT_MOUSEWHEEL, self.on_mousewheel)
        self.Bind(wx.EVT_MOTION, self.on_mousemove)
        #self.Bind(wx.EVT_MOUSE_EVENTS, self.on_mouse_event)


    def on_key_event(self, evt):
# EVT_KEY_DOWN
# EVT_KEY_UP
# EVT_CHAR
        #wx.LogMessage(f"Handling key event {evt.EventType}, for id {evt.Id}")
        evt.Skip()

    def on_mousemove(self, evt):
        cpos = evt.GetPosition()


        vorig = self.GetViewStart()
        corig = self.GetClientAreaOrigin()

        vvorig = (int(vorig[0]*SCROLL_RATE), int(vorig[1]*SCROLL_RATE))

        vsiz = self.GetVirtualSize()
        csiz = self.GetClientSize()
        isiz = (self.img.width, self.img.height)
        ssiz = (int(self.img.width * self.scale), int(self.img.height * self.scale))
        nsiz = (vvorig[0] + csiz[0], vvorig[1] + csiz[1])
        npos = (cpos[0] + vvorig[0], cpos[1] + vvorig[1])
        
        vscal = (self.GetScaleX(), self.GetScaleY())
        cscal = self.GetContentScaleFactor()
        self.scale

        self.GetGrandParent().sb.SetStatusText(f"@{cpos} {corig}-{csiz} @{npos}",0)
        self.GetGrandParent().sb.SetStatusText(f"{vvorig}-{vsiz} {nsiz}",1)
        self.GetGrandParent().sb.SetStatusText(f"{isiz} {ssiz}",2)


    def on_mouse_event(self, evt):
# EVT_LEFT_DOWN
# EVT_LEFT_UP
# EVT_LEFT_DCLICK
# EVT_MIDDLE_*
# EVT_RIGHT_*
# EVT_MOUSE_AUX1_*
# EVT_MOUSE_AUX2_*
# EVT_MOUSEWHEEL
# EVT_MOUSE_EVENTS
# EVT_MAGNIFY
        wx.LogMessage(f"Handling mouse event {evt.EventType} for id {evt.Id}")
        evt.Skip()

    def on_mousewheel(self, evt):
        if evt.ControlDown():
            if evt.GetWheelAxis() == 0:
                # Y direction.
                oldscale = self.scale
                adj = math.pow(2,evt.GetWheelRotation()/ROT_SCALE)
                self.scale = oldscale * adj
                if self.scale < 0.001:
                    self.scale = 0.001

                # Ideally, we'd fine the x/y position within the panel,
                # and convert that, given the current scale and viewport,
                # to a real viewport coordinate.
                # Then, when we scale, we'd keep the mouse point at the
                # same viewport coordinates, by moving the viewport,
                # as we scroll.
                spos = wx.GetMousePosition()
                cpos = self.ScreenToClient(spos)


                vorig = self.GetViewStart()
                corig = self.GetClientAreaOrigin()

                vsiz = self.GetVirtualSize()
                csiz = self.GetClientSize()
                isiz = (self.img.width, self.img.height)
                ssiz = (int(self.img.width * self.scale), int(self.img.height * self.scale))

                vscal = (self.GetScaleX(), self.GetScaleY())
                cscal = self.GetContentScaleFactor()
                self.scale

                self.GetGrandParent().sb.SetStatusText(f"@{cpos} {corig}-{csiz}",0)
                self.GetGrandParent().sb.SetStatusText(f"{vorig}-{vsiz}",1)
                self.GetGrandParent().sb.SetStatusText(f"{isiz} {ssiz}",2)


                wx.LogMessage(f"Mousewheel + CTRL, Y: {evt.GetWheelRotation():+d}, old scale={oldscale}, adj={adj}, new scale={self.scale}")

                self.GetGrandParent().sb.SetStatusText(f"Zoom: {self.scale*100:5.1f}%", 3)
                self.Refresh()
                self.Layout()
        else:
            evt.Skip()


 #   def on_paint(self, evt):
    def OnDraw(self, dc):
        dc.SetBackground(wx.Brush('white'))
        dc.Clear()

        if self.img is not None:
            self.SetVirtualSize(int(self.img.width*self.scale), int(self.img.height*self.scale))
            self.SetScrollRate(SCROLL_RATE,SCROLL_RATE)

            ctx = wx.GraphicsContext.Create(dc)
            self.img.RenderToGC(ctx, self.scale)

            # Draw in a vertical line, showing the edge of the SVG canvas
            dc.DrawLine(int(self.img.width*self.scale), 0, int(self.img.width*self.scale), int(self.Size.height*self.scale))
            # Draw in a horizontal line, showing the edge of the SVG canvas
            dc.DrawLine(0, int(self.img.height*self.scale), int(self.Size.width*self.scale), int(self.img.height*self.scale))


class RenderFrame(wx.Frame):
    def __init__(self, parent, filename, initial_scale, geometry):
        (width, _, height) = geometry.partition('x')
        wx.Frame.__init__(self, parent, title=f"SVG Re-re: {filename}", size=wx.Size(int(width), int(height)))

        self.filename = filename
        self.mb = wx.MenuBar()
        self.SetMenuBar(self.mb)

        self.fileMenu = wx.Menu()
        self.fileMenu.Append(wx.ID_OPEN)
        self.fileMenu.Append(wx.ID_NEW)
        self.fileMenu.Append(wx.ID_CLOSE)
        self.fileMenu.Append(wx.ID_SAVE)
        self.fileMenu.Append(wx.ID_SAVEAS)
        self.fileMenu.Append(wx.ID_PREFERENCES)
        self.fileMenu.Append(wx.ID_REVERT_TO_SAVED)
        self.fileMenu.AppendSeparator()
        self.fileMenu.Append(wx.ID_EXIT)

        self.testMenu = wx.Menu()
        self.testMenu.Append(wx.ID_ZOOM_100)
        self.testMenu.Append(wx.ID_ZOOM_FIT)
        self.testMenu.Append(wx.ID_ZOOM_IN)
        self.testMenu.Append(wx.ID_ZOOM_OUT)
        self.testMenu.AppendSeparator()
        self.testMenu.Append(wx.ID_UNDO)
        self.testMenu.Append(wx.ID_REDO)
        self.testMenu.Append(wx.ID_BACKWARD)
        self.testMenu.Append(wx.ID_FORWARD)

        self.winMenu = wx.Menu()
        self.winMenu.AppendCheckItem(wx.ID_ANY, "Render")
        self.winMenu.AppendCheckItem(wx.ID_ANY, "Source")
        self.winMenu.AppendCheckItem(wx.ID_ANY, "Logs")

        self.helpMenu = wx.Menu()
        self.helpMenu.Append(wx.ID_ABOUT)
        self.helpMenu.Append(wx.ID_HELP)

        self.mb.Append(self.fileMenu, "File")
        self.mb.Append(self.testMenu, "Test")
        self.mb.Append(self.winMenu, "Window")
        self.mb.Append(self.helpMenu, "Help")


        self.tb = self.CreateToolBar()
        self.tb.AddCheckTool(wx.ID_ANY, "A", wx.BitmapBundle())
        self.tb.AddCheckTool(wx.ID_ANY, "B", wx.BitmapBundle())
        self.tb.AddSeparator()
        self.tb.AddTool(wx.ID_BACKWARD, "Back", wx.BitmapBundle())
        self.tb.AddTool(wx.ID_FORWARD, "Forward", wx.BitmapBundle())
        self.tb.Realize()

        self.sb = self.CreateStatusBar(4)
        self.sb.SetStatusWidths([-1,-1,-1,250])
        self.sb.SetStatusText(f"Zoom: {initial_scale*100:3.1f}%", 3)

        self.cp = wx.SplitterWindow(self, style=wx.SP_LIVE_UPDATE)
        self.render_pane = RenderPane(self.cp, initial_scale)

        self.rhs = wx.SplitterWindow(self.cp, style=wx.SP_LIVE_UPDATE)

        self.source_tc = wx.TextCtrl(self.rhs, style= wx.TE_MULTILINE | wx.TE_READONLY)
        self.log_tc = wx.TextCtrl(self.rhs, style=wx.TE_MULTILINE | wx.TE_READONLY)
        wx.Log.SetActiveTarget(wx.LogTextCtrl(self.log_tc))

        self.cp.SplitVertically(self.render_pane, self.rhs)
        self.cp.SetSashGravity(0.5)
        self.rhs.SplitHorizontally(self.source_tc, self.log_tc)
        self.rhs.SetSashGravity(0.5)

        self.Bind(wx.EVT_MENU, self.on_menu)
        self.Bind(wx.EVT_CLOSE, self.on_close)
        self.Bind(wx.EVT_END_SESSION, self.on_end_session)
        self.Bind(wx.EVT_TIMER, self.on_timer_event)

        self.Show()

    def on_menu(self, evt):
        wx.LogMessage(f"Handling menu event {evt.EventType}, for id {evt.Id}")
        if evt.Id == wx.ID_CLOSE:
            self.Close()
        elif evt.Id == wx.ID_EXIT:
            wx.Exit()

    def on_close(self, evt):
        wx.LogMessage(f"Handling close event {evt.EventType}, for id {evt.Id}")
        evt.Skip()

    def on_end_session(self, evt):
        wx.LogMessage(f"Handling end session event {evt.EventType}, for id {evt.Id}")
        evt.Skip()

    def on_fs_event(self, evt):
        try:
            self.source_tc.LoadFile(evt.Path)
        except Exception as e:
            wx.LogError(f"Problems loading {evt.Path} into the source text pane.")

        try:
            self.render_pane.img = wx.svg.SVGimage.CreateFromFile(evt.Path)
        except Exception as e:
            wx.LogError(f"Problems loading {evt.Path} into the SVG render pane.")

        self.render_pane.Refresh()
        self.render_pane.Layout()

    def on_timer_event(self, evt):
        wx.LogMessage(f"Handling timer event {evt.EventType}, for id {evt.Id}")

    def setup_startup(self):
        self.fsw = wx.FileSystemWatcher()
        wx.LogMessage(f"Adding a watch on file {self.filename}")
        self.fsw.Add(self.filename, wx.FSW_EVENT_MODIFY)
        self.fsw.SetOwner(self)
        self.Bind(wx.EVT_FSWATCHER, self.on_fs_event)
        self.source_tc.LoadFile(self.filename)
        self.render_pane.img = wx.svg.SVGimage.CreateFromFile(self.filename)

class RenderApp(wx.App):
    def __init__(self, fn, scale, geometry):
        self.frames = []
        wx.App.__init__(self, False)
        f = RenderFrame(None, fn, scale, geometry)
        self.frames.append(f)
        self.SetTopWindow(f)
        f.Show(True)

    def OnEventLoopEnter(self, loop):
        if loop is not None and loop.IsMain():
            wx.LogMessage("RenderApp entering main loop.")
            for f in self.frames:
                f.setup_startup()

parser = argparse.ArgumentParser(prog='svg-re-renderer',
                                 description="Display SVG files with continuous updates.",
                                 epilog="")
parser.add_argument('FILENAME', help="Initial file to render.")
parser.add_argument("--geometry","-g",metavar="GEOMETRY", help="Specify initial window size.",default=f"{DEF_WIDTH}x{DEF_HEIGHT}")
parser.add_argument("--scale","-s", metavar="SCALE", help="Initial image scale.", default=1.0, type=float)
args = parser.parse_args()

app = RenderApp(args.FILENAME, args.scale, args.geometry)
wx.LogMessage("RenderApp creation complete.  MainLoop starting.")
app.MainLoop()

exit(0)
