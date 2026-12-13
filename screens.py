"""Modern, clean ocean-themed screens for POGC ROV Survey."""
from datetime import datetime
from pathlib import Path
from kivy.metrics import dp, sp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.uix.image import Image
from kivy.uix.screenmanager import Screen
from kivy.graphics import Color, Rectangle
from core.config import PROJECT_NAME, REPORT_PLACEHOLDER
from core.data_manager import default_data
from ui.widgets import (add_section, add_field, add_action_button, make_label,
                        make_card, paint, NAVY, PANEL, PANEL_ALT, CYAN, TEAL,
                        WHITE, MUTED, RED)


def screen_bg(screen):
    with screen.canvas.before:
        Color(*NAVY); screen._bg = Rectangle(pos=screen.pos, size=screen.size)
    screen.bind(pos=lambda o,v:setattr(o._bg,'pos',v), size=lambda o,v:setattr(o._bg,'size',v))


def base_button(text, color=TEAL, height=48):
    return Button(text=text, size_hint_y=None, height=dp(height), font_size=sp(14), bold=True,
                  color=WHITE, background_normal='', background_down='', background_color=color)


class HomeScreen(Screen):
    def __init__(self, app, **kwargs):
        super().__init__(name='home', **kwargs); self.app=app; screen_bg(self)
        root=BoxLayout(orientation='vertical', padding=dp(16), spacing=dp(12))
        hero=FloatLayout(size_hint_y=None,height=dp(230))
        image_path=Path(__file__).resolve().parent.parent/'assets'/'rov_hero.png'
        hero.add_widget(Image(source=str(image_path), allow_stretch=True, keep_ratio=False))
        shade=BoxLayout(orientation='vertical', padding=[dp(18),dp(22)], spacing=dp(5))
        with shade.canvas.before:
            Color(0.01,0.07,0.13,.62); shade._shade=Rectangle(pos=shade.pos,size=shade.size)
        shade.bind(pos=lambda o,v:setattr(o._shade,'pos',v),size=lambda o,v:setattr(o._shade,'size',v))
        shade.add_widget(make_label('POGC ROV SURVEY',25,WHITE,True,42))
        shade.add_widget(make_label('OFFSHORE INSPECTION  •  PROJECT CONTROL',11,(.72,.91,.96,1),True,26))
        shade.add_widget(Label(text='Underwater survey, simplified.',font_size=sp(15),color=WHITE,halign='left'))
        hero.add_widget(shade); root.add_widget(hero)
        root.add_widget(make_label('PROJECT WORKSPACE',12,CYAN,True,26))
        cards=make_card(); cards.add_widget(make_label('What would you like to do?',18,WHITE,True,34))
        add_action_button(cards,'＋  NEW SURVEY REPORT',app.open_new_report,CYAN,54)
        add_action_button(cards,'▤  PREVIOUS REPORTS',app.open_history,(.10,.35,.43,1),50)
        add_action_button(cards,'⚙  MANAGE PIPELINES',app.open_pipeline_manager,(.15,.25,.34,1),50)
        root.add_widget(cards)
        root.add_widget(make_label('ROV SURVEY MANAGEMENT  |  v2',10,MUTED,False,22,'center'))
        self.add_widget(root)


class PipelineSelectScreen(Screen):
    def __init__(self, app, **kwargs):
        super().__init__(name='pipeline_select', **kwargs); self.app=app; screen_bg(self)
        root=BoxLayout(orientation='vertical',padding=dp(14),spacing=dp(10))
        self.heading=make_label('SELECT PIPELINE',20,CYAN,True,48)
        root.add_widget(self.heading)
        back=base_button('←  BACK TO HOME',(0.13,.23,.31,1),42); back.bind(on_press=lambda *_:app.go_home()); root.add_widget(back)
        scroll=ScrollView(); self.items=BoxLayout(orientation='vertical',size_hint_y=None,spacing=dp(10),padding=dp(3)); self.items.bind(minimum_height=self.items.setter('height')); scroll.add_widget(self.items); root.add_widget(scroll)
        self.add_widget(root)
    def refresh(self,mode):
        self.mode=mode; self.heading.text='CHOOSE A PIPELINE  ·  '+('NEW REPORT' if mode=='new' else 'REPORT HISTORY'); self.items.clear_widgets()
        for pid,p in self.app.pipelines.items():
            count=sum(1 for r in self.app.records if r.get('pipeline_id')==pid)
            card=make_card(size_hint_y=None,height=dp(94))
            row=BoxLayout(spacing=dp(10))
            row.add_widget(make_label('◉',25,CYAN,True,40))
            info=BoxLayout(orientation='vertical',spacing=dp(2))
            info.add_widget(make_label(p['name'],17,WHITE,True,34))
            info.add_widget(make_label(f"{p['length']:g} km  ·  {count} reports",12,MUTED,False,25))
            row.add_widget(info)
            open_btn=base_button('OPEN  ›',TEAL,44); open_btn.size_hint_x=None; open_btn.width=dp(100)
            open_btn.bind(on_press=lambda _b,key=pid:self.app.select_pipeline(key,self.mode)); row.add_widget(open_btn)
            card.add_widget(row); self.items.add_widget(card)
        if not self.app.pipelines:self.items.add_widget(make_label('No pipelines yet. Add one in Manage Pipelines.',14,MUTED,False,70,'center'))


class PipelineManagerScreen(Screen):
    def __init__(self,app,**kwargs):
        super().__init__(name='pipeline_manager',**kwargs); self.app=app; screen_bg(self)
        root=BoxLayout(orientation='vertical',padding=dp(14),spacing=dp(9))
        root.add_widget(make_label('PIPELINE MANAGEMENT',20,CYAN,True,44))
        form=make_card(); form.add_widget(make_label('ADD A PIPELINE',14,WHITE,True,30))
        self.name_input=add_field(form,'Pipeline name',allow_text=True)
        self.length_input=add_field(form,'Pipeline length (km)')
        add_action_button(form,'＋  ADD PIPELINE',self.add_pipeline,CYAN,48); root.add_widget(form)
        root.add_widget(make_label('REGISTERED PIPELINES',13,CYAN,True,30))
        scroll=ScrollView(); self.listbox=BoxLayout(orientation='vertical',size_hint_y=None,spacing=dp(8)); self.listbox.bind(minimum_height=self.listbox.setter('height')); scroll.add_widget(self.listbox); root.add_widget(scroll)
        add_action_button(root,'←  BACK TO HOME',self.app.go_home,(.13,.23,.31,1),44); self.add_widget(root)
    def refresh(self):
        self.listbox.clear_widgets()
        for pid,p in self.app.pipelines.items():
            row=make_card(orientation='horizontal',size_hint_y=None,height=dp(64),padding=dp(8))
            row.add_widget(make_label(f"{p['name']}\n{p['length']:g} km",14,WHITE,True,48))
            edit=base_button('EDIT',(.12,.37,.45,1),40); edit.size_hint_x=None; edit.width=dp(72)
            delete=base_button('DELETE',RED,40); delete.size_hint_x=None; delete.width=dp(78)
            edit.bind(on_press=lambda *_ ,key=pid:self.app.edit_pipeline(key)); delete.bind(on_press=lambda *_ ,key=pid:self.app.delete_pipeline(key))
            row.add_widget(edit); row.add_widget(delete); self.listbox.add_widget(row)
    def add_pipeline(self,*_):
        try:self.app.add_pipeline(self.name_input.text,self.length_input.text); self.name_input.text=''; self.length_input.text=''
        except ValueError as e:self.app.show_message('Invalid pipeline',str(e))


class HistoryScreen(Screen):
    def __init__(self, app, **kwargs):
        super().__init__(name='history', **kwargs); self.app=app; screen_bg(self)
        root=BoxLayout(orientation='vertical',padding=dp(14),spacing=dp(9))
        header=BoxLayout(size_hint_y=None,height=dp(48)); header.add_widget(make_label('PIPELINE REPORTS',19,CYAN,True,44))
        back=base_button('PIPELINES',(.13,.23,.31,1),40); back.size_hint_x=None; back.width=dp(110); back.bind(on_press=lambda *_:app.open_history()); header.add_widget(back); root.add_widget(header)
        self.scroll=ScrollView(); self.items_box=BoxLayout(orientation='vertical',size_hint_y=None,spacing=dp(9),padding=dp(3)); self.items_box.bind(minimum_height=self.items_box.setter('height')); self.scroll.add_widget(self.items_box); root.add_widget(self.scroll); self.add_widget(root)
    def refresh(self,reports,pipeline):
        self.items_box.clear_widgets()
        self.items_box.add_widget(make_label(f"{pipeline['name']}  ·  {pipeline['length']:g} km",15,WHITE,True,36))
        if not reports:self.items_box.add_widget(make_label('No reports for this pipeline yet.',14,MUTED,False,70,'center')); return
        for index,record in reversed(list(enumerate(reports))):
            date=record.get('report_datetime','')
            try:date=datetime.fromisoformat(date).strftime('%d %b %Y  ·  %H:%M')
            except (ValueError,TypeError):pass
            distance=record.get('inputs',{}).get('total_hour',record.get('inputs',{}).get('segment_hour','0')) or '0'
            card=make_card(size_hint_y=None,height=dp(112),padding=dp(9))
            card.add_widget(make_label(f'REPORT {index+1:03d}     {date}',13,CYAN,True,30))
            card.add_widget(make_label(f'Survey distance: {distance} km',13,WHITE,False,25))
            actions=BoxLayout(size_hint_y=None,height=dp(38),spacing=dp(7)); rid=record['id']
            for title,callback,color in [('VIEW',self.app.view_report,(.12,.35,.45,1)),('EDIT',self.app.edit_report,TEAL),('DELETE',self.app.confirm_delete_report,RED)]:
                b=base_button(title,color,36); b.bind(on_press=lambda _b,cb=callback,key=rid:cb(key)); actions.add_widget(b)
            card.add_widget(actions); self.items_box.add_widget(card)


class ROVScreen(Screen):
    def __init__(self, app, data, **kwargs):
        super().__init__(name='form', **kwargs); self.app=app; self.data=data; self.fields={}; screen_bg(self)
        root=BoxLayout(orientation='vertical',padding=dp(10),spacing=dp(8))
        scroll=ScrollView(do_scroll_x=False,bar_width=dp(4))
        self.content=BoxLayout(orientation='vertical',size_hint_y=None,spacing=dp(10),padding=[dp(4),dp(5),dp(4),dp(15)])
        self.content.bind(minimum_height=self.content.setter('height')); scroll.add_widget(self.content); root.add_widget(scroll)
        self._add_header(); self._add_progress_summary(); self._add_project_inputs(); self._add_hourly_inputs(); self._add_description(); self._add_report_buttons(); self._add_output(); self.add_widget(root)
    def _add_header(self):
        self.report_header=make_label(f'ROV SURVEY REPORT  ·  {self.app.selected_pipeline_name}',19,CYAN,True,42); self.content.add_widget(self.report_header)
        self.date_label=make_label(datetime.now().strftime('%d %b %Y').upper(),12,MUTED,False,24); self.content.add_widget(self.date_label)
        add_action_button(self.content,'←  BACK TO HOME',self.app.go_home,(.13,.23,.31,1),42)
    def _add_progress_summary(self):
        add_section(self.content,'CURRENT PROJECT PROGRESS')
        card=make_card(size_hint_y=None,height=dp(172)); self.summary=Label(text='',markup=True,font_size=sp(14),color=WHITE,halign='left',valign='middle')
        self.summary.bind(size=lambda obj,size:setattr(obj,'text_size',(size[0],None))); card.add_widget(self.summary); self.content.add_widget(card)
    def _field(self,key,title,value='',integer=False,text_input=False):self.fields[key]=add_field(self.content,title,value=value,integer=integer,text_input=text_input)
    def _add_project_inputs(self):
        add_section(self.content,'PROJECT INFORMATION')
        self._field('segment_length','Pipeline Length (km) · Automatic',self.data.get('segment_length') or '')
        self.fields['segment_length'].readonly=True
        self._field('total_anodes','Total Number of Anodes (QTY)',self.data.get('total_anodes') or '',integer=True)
    def _add_hourly_inputs(self):
        add_section(self.content,'HOURLY SURVEY INPUT')
        self._field('total_hour','ROV Survey Distance This Interval (km)')
        add_section(self.content,'SURVEY TIME')
        self._field('start_time','Survey Start Time (HH:MM)',text_input=True); self._field('end_time','Survey End Time (HH:MM)',text_input=True)
        add_section(self.content,'ROV RECOVERY DURATION')
        self._field('recovery_hours','Recovery Hours',integer=True); self._field('recovery_minutes','Recovery Minutes',integer=True)
        add_section(self.content,'HOURLY ANODE MEASUREMENT')
        self._field('direct','Direct Measurement (QTY)',integer=True); self._field('direct_not_identified','Direct Measure Not Identified (QTY)',integer=True)
        self._field('indirect','Indirect Measurement (QTY)',integer=True); self._field('indirect_not_identified','Indirect Measure Not Identified (QTY)',integer=True)
    def _add_description(self):
        add_section(self.content,'DESCRIPTION')
        self.description=TextInput(hint_text='Write operation description here...',multiline=True,font_size=sp(14),size_hint_y=None,height=dp(110),padding=dp(10),background_normal='',background_color=(.91,.96,.98,1),foreground_color=(.035,.10,.16,1))
        self.content.add_widget(self.description)
    def _add_report_buttons(self):
        add_section(self.content,'REPORT ACTIONS')
        self.generate_button=add_action_button(self.content,'SAVE NEW REPORT',self.app.generate_report,CYAN,50)
        add_action_button(self.content,'COPY REPORT',self.app.copy_report,TEAL,46)
        add_action_button(self.content,'RESET ALL REPORTS',self.app.confirm_reset,RED,44)
    def _add_output(self):
        add_section(self.content,'GENERATED REPORT')
        self.output=TextInput(text=REPORT_PLACEHOLDER,multiline=True,font_size=sp(12),size_hint_y=None,height=dp(380),padding=dp(10),background_normal='',background_color=(.91,.96,.98,1),foreground_color=(.035,.10,.16,1))
        self.content.add_widget(self.output)
    def update_summary(self,data,total_project):
        total=float(data['total_survey']); segment=float(data['segment_survey']); length=float(data['segment_length'])
        total_pct=total/total_project*100 if total_project else 0; segment_pct=segment/length*100 if length>0 else 0
        identified=int(data['direct'])+int(data['indirect']); not_identified=int(data['direct_not_identified'])+int(data['indirect_not_identified']); accounted=identified+not_identified
        overall_pct=identified/accounted*100 if accounted else 0; speed=data.get('last_interval_speed'); speed_text=f'{speed:.3f} km/h' if speed is not None else 'N/A - First report'
        self.summary.text=(f'[b]TOTAL PROJECT[/b]   {total:.2f} / {total_project:.0f} km   ·   {total_pct:.2f}%\n'
          f'[b]SELECTED PIPELINE[/b]   {segment:.2f} / {length:.2f} km   ·   {segment_pct:.2f}%\n'
          f'[b]IDENTIFIED ANODES[/b]   {identified} QTY\n[b]NOT IDENTIFIED[/b]   {not_identified} QTY\n'
          f'[b]ANODE IDENTIFICATION[/b]   {overall_pct:.2f}%\n[b]LAST SURVEY SPEED[/b]   {speed_text}')
    def get_report_inputs(self):
        values={key:widget.text for key,widget in self.fields.items()}
        values['segment_length']=str(self.app.selected_pipeline_length)
        # Keep the legacy key in stored data for compatibility, but both values are identical.
        values['segment_hour']=values.get('total_hour','0')
        values['description']=self.description.text
        return values
    def load_record(self,record,progress_before):
        self.report_header.text=f'ROV SURVEY REPORT  ·  {self.app.selected_pipeline_name}'; self.data=progress_before; self.update_summary(progress_before,self.app.total_project)
        inputs=record.get('inputs',{})
        for key,widget in self.fields.items():widget.text=str(inputs.get(key,inputs.get('total_hour','') if key=='total_hour' else ''))
        self.description.text=inputs.get('description',''); self.output.text=record.get('report',REPORT_PLACEHOLDER); self.date_label.text=record.get('report_datetime','')[:10]; self.generate_button.text='SAVE REPORT CHANGES'
    def prepare_new(self,current_data):
        self.report_header.text=f'ROV SURVEY REPORT  ·  {self.app.selected_pipeline_name}'; self.data=current_data; self.update_summary(current_data,self.app.total_project)
        for widget in self.fields.values():widget.text=''
        self.fields['segment_length'].text=str(self.app.selected_pipeline_length); self.fields['total_anodes'].text=str(current_data.get('total_anodes') or '')
        self.description.text=''; self.output.text=REPORT_PLACEHOLDER; self.date_label.text=datetime.now().strftime('%d-%b-%Y').upper(); self.generate_button.text='SAVE NEW REPORT'
    def clear_all(self):
        for widget in self.fields.values():widget.text=''
        self.description.text=''; self.output.text=REPORT_PLACEHOLDER; self.update_summary(default_data(),self.app.total_project)
