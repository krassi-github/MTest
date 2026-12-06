from ._anvil_designer import MainTemplate
from anvil import *
import anvil.server
import anvil.js
from anvil.js import window
import datetime
from .. import Globals
from . Change import Change
from .. Intestine import Intestine

import json
from anvil import alert
from anvil.js.window import b6GetMeasurements

# status FORMAT
'''    s = {"p_id": r[p_id], "name": r[name], "code": r[r_m_code], "morning": r[morning],
         "m_ex": False, "noon": r[noon], "n_ex": False, "evening": r[evening],
         "e_ex": False, "on_need": r[on_need], "o_ex": False}'''


class Main(MainTemplate):
  def __init__(self, **properties):
    # Set Form properties and Data Bindings.
    self.init_components(**properties)
    # Any code you write here will run before the form opens.
    self.left_b.width = "90%"
    self.right_b.width = "90%"
    self.edit.width = "90%"      #  self.spacer_1
    #self.flow_panel_1.width = "330"

    if not Globals.cur_date:
      Globals.cur_date = anvil.server.call("get_time")
    self.show_date()
    self.is_pwa_on_mobile()
    #                                                          
    content_panel = anvil.js.get_dom_node(self.content_panel)
    content_panel.addEventListener('touchstart', self.on_touch_start)
    content_panel.addEventListener('touchmove', self.on_touch_move)
    content_panel.addEventListener('touchend', self.on_touch_end)  
    self.touch_start_y = None
    self.touch_end_y = None    
    # If there is a poll timer
    #if Globals.is_pwa and Globals.is_mobile:
      #self.timer_1.interval = None
      
    self.refresh_data(Globals.cur_date)


  # Handling the content panel for usage by lower leves (Intestine & IntestineView)
  def hide_main_ui(self):
    self._main_ui_visibility = {}

    for component in self.get_components():
      if component is self.content_panel:
        continue

      self._main_ui_visibility[component] = component.visible
      component.visible = False
    

  def show_main_ui(self):
    for component, was_visible in self._main_ui_visibility.items():
      component.visible = was_visible  
    self._main_ui_visibility = {}


  # To combat a scroll issue    № 04-10-2026  =======================================================
  


  def reset_scroll(self):
    def do_reset():
      w = anvil.js.window

      for selector in (".content", ".nav-holder"):
        el = w.document.querySelector(selector)
        if el:
          el.scrollTop = 0

      w.scrollTo(0, 0)

      doc = w.document.scrollingElement
      if doc:
        doc.scrollTop = 0

    anvil.js.window.setTimeout(do_reset, 200)

  # Handling app bar
  import anvil.js
  # Коригираща версия (тушира действията на HTML- a) 05-10-2026 23:42
  '''вече .content.top = 106 и преди, и след връщането. 
  Причината беше невъзстановеното отстояние за горната лента. 
  Поправката е resize събитието в hide_app_bar() и show_app_bar().'''
  def hide_app_bar(self):
    w = anvil.js.window
    bar = w.document.querySelector(".app-bar")
    if bar:
      bar.style.display = "none"
      w.dispatchEvent(anvil.js.new(w.Event, "resize"))  #w.dispatchEvent(w.Event.new("resize"))

  def show_app_bar(self):
    w = anvil.js.window
    bar = w.document.querySelector(".app-bar")
    if bar:
      bar.style.display = ""
      w.dispatchEvent(anvil.js.new(w.Event, "resize"))  #w.dispatchEvent(w.Event.new("resize"))


  # ----------------------------------------------------------------------------------------------------
  def refresh_data(self, date):
    r = Globals.load_data(date)
    r1 = Globals.load_prescribed(date)
    self.repeating_panel_1.items = Globals.status
    #print("REFRESH DATA\n", self.repeating_panel_1.items[-2:])
    # self.dgnst.text = Globals.status
    if r < 0 or r1 < 0:
      self.date.text = f"Message ={r}   = {r1}"
      self.date.foreground = "red"

  def show_date(self):
    self.date.text = Globals.cur_date[:10]
    
  def is_pwa_on_mobile(self,**kwargs):
    is_pwa = anvil.js.window.matchMedia("(display-mode: standalone)").matches
    is_mobile = anvil.js.window.navigator.userAgent.lower().find("mobi") > -1
    Globals.is_pwa = is_pwa
    Globals.is_mobile = is_mobile


  # Bunch of handlers 3d party
  def on_touch_start(self, event):
    self.touch_start_y = event.touches[0].clientY

  def on_touch_move(self, event):
    self.touch_end_y = event.touches[0].clientY

  def on_touch_end(self, event):
    if self.touch_start_y is not None and self.touch_end_y is not None:
      pull_distance = self.touch_end_y - self.touch_start_y
      if pull_distance > 50:
        self.refresh_data(Globals.cur_date)
    self.touch_start_y = None
    self.touch_end_y = None


  def show_move(self, direction):
    if direction == "up":
      new_date = datetime.datetime.strptime(Globals.cur_date, "%Y/%m/%d %H:%M") - datetime.timedelta(days=1)
    else:
      new_date = datetime.datetime.strptime(Globals.cur_date, "%Y/%m/%d %H:%M") + datetime.timedelta(days=1)
    Globals.cur_date = datetime.datetime.strftime(new_date, "%Y/%m/%d %H:%M")
    self.show_date()
    self.refresh_data(Globals.cur_date)

  
  def show_main_content(self):
    self.content_panel.clear()
    self.content_panel.add_component(self.flow_panel_2)
    self.content_panel.add_component(self.data_grid_1)
    self.content_panel.add_component(self.dgnst)

  # ---------------------------------------------------------------------------------------------------
  # Button HANDLERS

  def left_b_click(self, **event_args):
    self.show_move("up")
    if Globals.entry_mode != "create":
      self.content_panel.raise_event_on_children("x-Date-Change")

  def right_b_click(self, **event_args):
    self.show_move("dn")
    if Globals.entry_mode != "create":
      self.content_panel.raise_event_on_children("x-Date-Change")


  @handle("intestine_btn", "click")
  def intestine_btn_click(self, **event_args):
    self.content_panel.clear()
    self.new_panel = Intestine(main_form=self)
    self.content_panel.add_component(self.new_panel)
    
  
  def edit_click(self, **event_args):
    Globals.entry_mode = "edit"
    self.content_panel.clear()
    self.new_panel = Change(main_form=self)
    self.content_panel.add_component(self.new_panel) 

  # ===============================================================================================
  # Microlife A7 BT import
  @handle("A7import_btn", "click")
  def A7import_btn_click(
    self,
    **event_args
  ):
    try:
      result = b6GetMeasurements()
  
      if result.records == 0:
        alert(
          (
            f"User {result.user}\n"
            "No measurements stored."
          ),
          title="B6 Sync"
        )
        return
  
      records = json.loads(
        result.recordsJson
      )
  
      sync = anvil.server.call(
        "b6_import",
        records,
        False
      )
  
      if sync["imported"] == 0:
        text = (
          f"User "
          f"{sync['device_user']}\n"
          f"Read: {sync['read']}\n"
          f"Already present: "
          f"{sync['duplicates']}\n"
          f"Legacy conflicts: "
          f"{sync['collisions']}\n\n"
          "Database is up to date"
        )
  
      else:
        text = (
          f"User "
          f"{sync['device_user']}\n"
          f"Read: {sync['read']}\n"
          f"Already present: "
          f"{sync['duplicates']}\n"
          f"New imported: "
          f"{sync['imported']}\n"
          f"Legacy conflicts: "
          f"{sync['collisions']}\n\n"
          "Sync completed"
        )
  
      alert(
        text,
        title="B6 Sync"
      )
  
    except Exception as err:
      alert(
        str(err),
        title="B6 Sync - ERROR"
      )

  ''' \\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\
  @handle("A7import_btn", "click")
  def A7import_btn_click(self, **event_args):
    try:
      result = a7GetMeasurements()
      if result.records == 0:
        alert(
          (
            f"User {result.user}\n"
            "No measurements stored."
          ),
          title="A7 Sync"
        )
        return
  
      records = json.loads(
        result.recordsJson
      )
  
      sync = anvil.server.call(
        "a7_import",
        records,
        False
      )
  
      if sync["collisions"] > 0:
        alert(
          (
            f"User {sync['device_user']}\n"
            f"Read: {sync['read']}\n"
            f"Collisions: {sync['collisions']}\n\n"
            "Nothing was imported"
          ),
          title="A7 Sync - ERROR"
        )
        return
  
      if sync["imported"] == 0:
        text = (
          f"User {sync['device_user']}\n"
          f"Read: {sync['read']}\n"
          f"Already present: "
          f"{sync['duplicates']}\n\n"
          "Database is up to date"
        )
  
      else:
        text = (
          f"User {sync['device_user']}\n"
          f"Read: {sync['read']}\n"
          f"Already present: "
          f"{sync['duplicates']}\n"
          f"New imported: "
          f"{sync['imported']}\n\n"
          "Sync completed"
        )
  
      alert(
        text,
        title="A7 Sync"
      )
  
    except Exception as err:
      alert(
        str(err),
        title="A7 Sync - ERROR"
      )
  '''