"""POGC ROV Survey Management - multi pipeline edition."""
import uuid
from copy import deepcopy
from datetime import datetime
from kivy.app import App
from kivy.metrics import dp
from kivy.core.window import Window
from kivy.core.clipboard import Clipboard
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.popup import Popup
from kivy.uix.textinput import TextInput
from kivy.uix.screenmanager import ScreenManager, NoTransition
from core.config import TOTAL_PROJECT, REPORT_PLACEHOLDER
from core.data_manager import load_archive, save_archive, reset_archive, default_data
from core.report_generator import generate_report
from ui.screens import HomeScreen, PipelineSelectScreen, PipelineManagerScreen, HistoryScreen, ROVScreen

class ROVApp(App):
    total_project = TOTAL_PROJECT

    def build(self):
        self.title = "POGC ROV Survey"
        Window.clearcolor = (0.025, 0.075, 0.13, 1)
        self.baseline, self.pipelines, self.records = load_archive()
        self.selected_pipeline_id = next(iter(self.pipelines), None)
        self.selected_pipeline_name = self.pipelines[self.selected_pipeline_id]["name"] if self.selected_pipeline_id else ""
        self.selected_pipeline_length = self.pipelines[self.selected_pipeline_id]["length"] if self.selected_pipeline_id else 0.0
        self.pipeline_states = {}
        self.data = default_data(); self.last_report = ""; self.editing_record_id = None
        self.manager = ScreenManager(transition=NoTransition())
        self.home_screen = HomeScreen(self)
        self.pipeline_select_screen = PipelineSelectScreen(self)
        self.pipeline_manager_screen = PipelineManagerScreen(self)
        self.history_screen = HistoryScreen(self)
        self.form_screen = ROVScreen(self, self.data)
        for screen in (self.home_screen,self.pipeline_select_screen,self.pipeline_manager_screen,self.history_screen,self.form_screen): self.manager.add_widget(screen)
        self.rebuild_records(self.records)
        self.manager.current="home"
        return self.manager

    def go_home(self,*_):
        self.editing_record_id=None; self.manager.current="home"

    def open_new_report(self,*_):
        self.editing_record_id=None; self.pipeline_select_screen.refresh("new"); self.manager.current="pipeline_select"

    def open_history(self,*_):
        self.pipeline_select_screen.refresh("history"); self.manager.current="pipeline_select"

    def open_pipeline_manager(self,*_):
        self.pipeline_manager_screen.refresh(); self.manager.current="pipeline_manager"

    def select_pipeline(self,pipeline_id,mode):
        p=self.pipelines[pipeline_id]
        self.selected_pipeline_id=pipeline_id; self.selected_pipeline_name=p["name"]; self.selected_pipeline_length=float(p["length"])
        if mode=="new":
            self.editing_record_id=None
            self.data=deepcopy(self.pipeline_states.get(pipeline_id,default_data()))
            self.form_screen.prepare_new(self.data); self.manager.current="form"
        else:
            subset=[r for r in self.records if r.get("pipeline_id")==pipeline_id]
            self.history_screen.refresh(subset,p); self.manager.current="history"

    def rebuild_records(self,records):
        """Replay all pipeline reports in global entry order; total ROV distance is shared."""
        states={pid:default_data() for pid in self.pipelines}
        # Legacy cumulative baseline is project-wide. Keep global distance; other baseline
        # counters are assigned to the first pipeline for backward compatibility.
        global_total=float(self.baseline.get("total_survey",0.0))
        first_id=next(iter(self.pipelines),None)
        if first_id:
            for key in ("segment_survey","direct","indirect","direct_not_identified","indirect_not_identified","total_anodes","segment_length"):
                states[first_id][key]=self.baseline.get(key,states[first_id].get(key))
        rebuilt=[]
        for idx,original in enumerate(records):
            rec=deepcopy(original); pid=rec.get("pipeline_id")
            if pid not in self.pipelines:
                raise ValueError(f"Report {idx+1} refers to a pipeline that no longer exists.")
            local=deepcopy(states[pid]); local["total_survey"]=global_total
            rec["pipeline_name"]=self.pipelines[pid]["name"]
            rec["progress_before"]=deepcopy(local)
            try:
                dt=datetime.fromisoformat(rec["report_datetime"]) if rec.get("report_datetime") else datetime.now()
                report,updated=generate_report(local,rec["inputs"],report_datetime=dt,pipeline_name=self.pipelines[pid]["name"])
            except Exception as error:
                raise ValueError(f"Report {idx+1} ({self.pipelines[pid]['name']}) cannot be recalculated. Changes were not saved.\n\nReason: {error}") from error
            global_total=float(updated["total_survey"])
            states[pid]=updated
            rec["report"]=report; rec["progress_after"]=deepcopy(updated); rebuilt.append(rec)
        for state in states.values():
            state["total_survey"] = global_total
        self.pipeline_states=states
        return rebuilt,global_total

    def commit_records(self,candidate):
        # rebuild_records mutates pipeline_states; restore it if persistence fails
        old_states=deepcopy(self.pipeline_states)
        rebuilt,total=self.rebuild_records(candidate)
        try: save_archive(self.baseline,self.pipelines,rebuilt)
        except Exception:
            self.pipeline_states=old_states; raise
        self.records=rebuilt
        return total

    def generate_report(self,instance):
        try:
            inputs=self.form_screen.get_report_inputs(); now=datetime.now()
            if self.editing_record_id:
                candidate=deepcopy(self.records)
                idx=next((i for i,r in enumerate(candidate) if r["id"]==self.editing_record_id),None)
                if idx is None: raise ValueError("The selected report no longer exists.")
                candidate[idx]["inputs"]=inputs; candidate[idx]["updated_at"]=now.isoformat()
                msg="Report updated. All later reports across all pipelines were recalculated."
            else:
                candidate=deepcopy(self.records)
                candidate.append({"id":str(uuid.uuid4()),"pipeline_id":self.selected_pipeline_id,
                    "pipeline_name":self.selected_pipeline_name,"created_at":now.isoformat(),
                    "updated_at":None,"report_datetime":now.isoformat(),"inputs":inputs,"report":""})
                msg="New pipeline report saved successfully."
            self.commit_records(candidate)
            self.data=deepcopy(self.pipeline_states[self.selected_pipeline_id])
            saved=next(r for r in self.records if r["id"]==self.editing_record_id) if self.editing_record_id else self.records[-1]
            self.last_report=saved["report"]; self.form_screen.output.text=self.last_report
            self.form_screen.update_summary(self.data,TOTAL_PROJECT)
            self.show_message("Success",msg)
        except (ValueError,OSError) as e:self.show_message("Save / Calculation Error",str(e))
        except Exception as e:self.show_message("Error",str(e))

    def edit_report(self,record_id):
        rec=next((r for r in self.records if r["id"]==record_id),None)
        if not rec:self.show_message("Notice","The selected report was not found."); return
        self.editing_record_id=record_id; pid=rec["pipeline_id"]; p=self.pipelines[pid]
        self.selected_pipeline_id=pid; self.selected_pipeline_name=p["name"]; self.selected_pipeline_length=float(p["length"])
        self.form_screen.load_record(rec,rec.get("progress_before",default_data())); self.manager.current="form"

    def view_report(self,record_id):
        rec=next((r for r in self.records if r["id"]==record_id),None)
        if not rec:return
        content=BoxLayout(orientation="vertical",padding=dp(8),spacing=dp(8))
        view=TextInput(text=rec.get("report",""),multiline=True,readonly=True,font_size=dp(13))
        close=Button(text="CLOSE",size_hint_y=None,height=dp(44)); content.add_widget(view); content.add_widget(close)
        pop=Popup(title=f"{rec.get('pipeline_name','Pipeline')} - Report",content=content,size_hint=(.94,.9)); close.bind(on_press=lambda *_:pop.dismiss()); pop.open()

    def confirm_delete_report(self,record_id):
        box=BoxLayout(orientation="vertical",padding=dp(12),spacing=dp(10)); box.add_widget(Label(text="Delete this report? Later reports across all pipelines will be recalculated."))
        row=BoxLayout(size_hint_y=None,height=dp(44),spacing=dp(8)); pop=Popup(title="Confirm deletion",content=box,size_hint=(.9,.32))
        yes=Button(text="DELETE"); no=Button(text="CANCEL"); yes.bind(on_press=lambda *_:self._delete_report(record_id,pop)); no.bind(on_press=lambda *_:pop.dismiss()); row.add_widget(yes); row.add_widget(no); box.add_widget(row); pop.open()

    def _delete_report(self,rid,pop):
        pop.dismiss()
        try:
            self.commit_records([r for r in deepcopy(self.records) if r["id"]!=rid]); self.editing_record_id=None
            self.select_pipeline(self.selected_pipeline_id,"history")
            self.show_message("Deleted","Report deleted and subsequent project progress recalculated.")
        except (ValueError,OSError) as e:self.show_message("Delete Error",str(e))

    def add_pipeline(self,name,length):
        name=(name or "").strip()
        try: km=float(length)
        except (TypeError,ValueError): raise ValueError("Enter a valid pipeline length in kilometres.")
        if not name or km<=0: raise ValueError("Pipeline name and a positive length are required.")
        if any(p["name"].casefold()==name.casefold() for p in self.pipelines.values()): raise ValueError("A pipeline with this name already exists.")
        pid=str(uuid.uuid4()); self.pipelines[pid]={"id":pid,"name":name,"length":km}; self.pipeline_states[pid]=default_data()
        self.commit_records(self.records); self.pipeline_manager_screen.refresh()

    def edit_pipeline(self,pid):
        p=self.pipelines[pid]; box=BoxLayout(orientation="vertical",padding=dp(10),spacing=dp(8))
        name=TextInput(text=p["name"],multiline=False); length=TextInput(text=str(p["length"]),multiline=False,input_filter="float")
        box.add_widget(Label(text="Pipeline name")); box.add_widget(name); box.add_widget(Label(text="Length (km)")); box.add_widget(length)
        row=BoxLayout(size_hint_y=None,height=dp(44)); pop=Popup(title="Edit pipeline",content=box,size_hint=(.9,.45))
        save=Button(text="SAVE"); cancel=Button(text="CANCEL"); row.add_widget(save); row.add_widget(cancel); box.add_widget(row)
        def apply(*_):
            try:
                new_name=name.text.strip(); km=float(length.text)
                if not new_name or km<=0: raise ValueError("Enter a name and positive length.")
                if any(k!=pid and x["name"].casefold()==new_name.casefold() for k,x in self.pipelines.items()): raise ValueError("Pipeline name already exists.")
                old=deepcopy(p); p["name"]=new_name; p["length"]=km
                # The saved report inputs use the pipeline's configured length.
                candidate=deepcopy(self.records)
                for r in candidate:
                    if r.get("pipeline_id")==pid:r["inputs"]["segment_length"]=str(km)
                try:self.commit_records(candidate)
                except Exception:
                    self.pipelines[pid]=old; raise
                if self.selected_pipeline_id==pid:self.selected_pipeline_name=new_name; self.selected_pipeline_length=km
                pop.dismiss(); self.pipeline_manager_screen.refresh()
            except Exception as e:self.show_message("Edit error",str(e))
        save.bind(on_press=apply); cancel.bind(on_press=lambda *_:pop.dismiss()); pop.open()

    def delete_pipeline(self,pid):
        if any(r.get("pipeline_id")==pid for r in self.records): self.show_message("Cannot delete","This pipeline has reports. Delete its reports first."); return
        p=self.pipelines.pop(pid); self.pipeline_states.pop(pid,None)
        try:self.commit_records(self.records)
        except Exception as e:self.pipelines[pid]=p; self.show_message("Delete error",str(e)); return
        self.pipeline_manager_screen.refresh()

    def copy_report(self,instance):
        text=self.form_screen.output.text
        if not text or text==REPORT_PLACEHOLDER:self.show_message("Notice","Open or generate a report first."); return
        Clipboard.copy(text); self.show_message("Copied","Report copied to clipboard.")

    def confirm_reset(self,instance):
        box=BoxLayout(orientation="vertical",padding=dp(10),spacing=dp(10)); box.add_widget(Label(text="Delete ALL reports and reset all pipeline progress? Pipeline definitions will be kept."))
        row=BoxLayout(size_hint_y=None,height=dp(45)); pop=Popup(title="Reset reports",content=box,size_hint=(.88,.34))
        yes=Button(text="RESET REPORTS"); no=Button(text="CANCEL"); row.add_widget(yes); row.add_widget(no); box.add_widget(row)
        yes.bind(on_press=lambda *_:self._reset_reports(pop)); no.bind(on_press=lambda *_:pop.dismiss()); pop.open()

    def _reset_reports(self,pop):
        pop.dismiss(); self.baseline=default_data(); self.records=[]
        try:
            save_archive(self.baseline,self.pipelines,self.records); self.rebuild_records([])
            self.data=deepcopy(self.pipeline_states.get(self.selected_pipeline_id,default_data())); self.form_screen.prepare_new(self.data)
            self.show_message("Reset","All reports and progress counters have been reset.")
        except OSError as e:self.show_message("Reset error",str(e))

    def show_message(self,title,message):
        Popup(title=title,content=Label(text=str(message),halign="center",valign="middle"),size_hint=(.88,.38)).open()

if __name__=="__main__": ROVApp().run()
