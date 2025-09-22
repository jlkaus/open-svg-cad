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

class RenderPane(wx.ScrolledCanvas):
    def __init__(self, parent):
        wx.ScrolledCanvas.__init__(self, parent, style=wx.BORDER_SIMPLE)

        self.Bind(wx.EVT_KEY_DOWN, self.on_key_event)
        self.Bind(wx.EVT_KEY_UP, self.on_key_event)
        self.Bind(wx.EVT_CHAR, self.on_key_event)
        self.Bind(wx.EVT_MOUSE_EVENTS, self.on_mouse_event)
        self.Bind(wx.EVT_PAINT, self.on_paint)
        self.Bind(wx.EVT_SCROLLWIN, self.on_scroll)


    def on_key_event(self, evt):
# EVT_KEY_DOWN
# EVT_KEY_UP
# EVT_CHAR
        #wx.LogMessage(f"Handling key event {evt.EventType}, for id {evt.Id}")
        pass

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
        #wx.LogMessage(f"Handling mouse event {evt.EventType}, for id {evt.Id}")
        pass

    def on_scroll(self, evt):
# EVT_SCROLLWIN_TOP
# EVT_SCROLLWIN_BOTTOM
# EVT_SCROLLWIN_LINEUP
# EVT_SCROLLWIN_LINEDOWN
# EVT_SCROLLWIN_PAGEUP
# EVT_SCROLLWIN_PAGEDOWN
        #wx.LogMessage(f"Handling scroll event {evt.EventType}, for id {evt.Id}")
        pass

    def on_paint(self, evt):
        dc = wx.BufferedPaintDC(self)
        dc.SetBackground(wx.Brush('white'))
        dc.Clear()

        try:
            img = wx.svg.SVGimage.CreateFromFile(sys.argv[1])
            dcdim = min(self.Size.width, self.Size.height)
            imgdim = min(img.width, img.height)
            scale = dcdim / imgdim
            width = int(img.width * scale)
            height = int(img.height * scale)

            ctx = wx.GraphicsContext.Create(dc)
            img.RenderToGC(ctx, scale)

            if img.width < self.Size.width:
                # Draw in a vertical line, showing the edge of the SVG canvas
                dc.DrawLine(int(img.width*scale), 0, int(img.width*scale), self.Size.height)
            if img.height < self.Size.height:
                # Draw in a horizontal line, showing the edge of the SVG canvas
                dc.DrawLine(0, int(img.height*scale), self.Size.width, int(img.height*scale))
        except:
            pass


class RenderFrame(wx.Frame):
    def __init__(self, parent, title):
        wx.Frame.__init__(self, parent, title=title, size=(DEF_WIDTH, DEF_HEIGHT))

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

        self.cp = wx.SplitterWindow(self, style=wx.SP_LIVE_UPDATE)
        self.render_pane = RenderPane(self.cp)

        self.rhs = wx.SplitterWindow(self.cp, style=wx.SP_LIVE_UPDATE)

        self.source_tc = wx.TextCtrl(self.rhs, style= wx.TE_MULTILINE)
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

    def on_close(self, evt):
        wx.LogMessage(f"Handling close event {evt.EventType}, for id {evt.Id}")
        evt.Skip()

    def on_end_session(self, evt):
        wx.LogMessage(f"Handling end session event {evt.EventType}, for id {evt.Id}")
        evt.Skip()

    def on_fs_event(self, evt):
        wx.LogMessage(f"Handling fs event {evt.EventType}, for id {evt.Id}. {evt.ChangeType} for {evt.Path}")
        self.source_tc.LoadFile(evt.Path)
        self.render_pane.Refresh()
        self.render_pane.Layout()

    def on_timer_event(self, evt):
        wx.LogMessage(f"Handling timer event {evt.EventType}, for id {evt.Id}")

    def setup_startup(self):
        self.fsw = wx.FileSystemWatcher()
        wx.LogMessage(f"Adding a watch on file {sys.argv[1]}")
        self.fsw.Add(sys.argv[1], wx.FSW_EVENT_MODIFY)
        self.fsw.SetOwner(self)
        self.Bind(wx.EVT_FSWATCHER, self.on_fs_event)
        self.source_tc.LoadFile(sys.argv[1])

class RenderApp(wx.App):
    def __init__(self):
        wx.App.__init__(self, False)

    def OnInit(self):
        self.frame = RenderFrame(None, "SVG Repeat Renderer")
        self.SetTopWindow(self.frame)
        self.frame.Show(True)
        return True

    def OnEventLoopEnter(self, loop):
        if loop is not None and loop.IsMain():
            wx.LogMessage("RenderApp entering main loop.")
            self.frame.setup_startup()



app = RenderApp()
wx.LogMessage("RenderApp creation complete.  MainLoop starting.")
app.MainLoop()

exit(0)
