from textual.app import App, ComposeResult
from textual.widgets import Header, DataTable, Label, Button
from textual.containers import Container, Horizontal
from fhir.resources.patient import Patient
from WorkflowOrchestrator import WorflowOrchestrator


class LabOpGridApp(App):
    CSS_PATH = "labop.tcss"
    

    def __init__(self):
        super().__init__()
        self.wflow = WorflowOrchestrator()
        self.serviceRequests =self.wflow.GetServiceRequests()
        self.tasks = self.wflow.GetTasks()
        self.opcount = len(self.serviceRequests) + len(self.tasks)

    def compose(self) -> ComposeResult:
        yield Header()

        with Horizontal(id="top-bar"):
            yield Label("Lab Operations Board", id="title")
            yield Button("Refresh", id="refresh-btn", variant="primary")
            yield Label(f"Total Tasks and Service Requests: {self.opcount}", id="count-label")

        with Container(id="grid-container"):
            self.table = DataTable(zebra_stripes=True)
            yield self.table
            
        # Main footer with two labels: left and right
        with Horizontal(id="footer-bar"):
           self.footer_label = Label("Select a task or service request", id="footer-label")
           self.srt_label = Label("", id="srt-label")
           yield self.footer_label
           yield self.srt_label

    def populate_table(self) -> None:
        self.table.clear()

         # ServiceRequests
        for srv in self.serviceRequests:
            self.table.add_row(
            "ServiceRequest",
            srv.id or "N/A",
            srv.status,
            srv.code.text or "N/A",
            srv.subject.reference if srv.subject else "N/A",
            "N/A",
            key=srv.id
            )

        # Tasks
        for task in self.tasks:
         parent = (
            task.basedOn[0].reference
            if task.basedOn
            else "N/A"
        )

         self.table.add_row(
            "Task",
            task.id or "N/A",
            task.status,
            task.code.text or "N/A",
            task.focus.reference if task.focus else "N/A",
            parent,
            key=task.id
        )


    def refresh_board(self) -> None:
         # Re-query FHIR
        self.serviceRequests = self.wflow.GetServiceRequests()
        self.tasks = self.wflow.GetTasks()

         # Update count
        self.opcount = len(self.serviceRequests) + len(self.tasks)

         # Update label
        count_label = self.query_one("#count-label", Label)
        count_label.update(f"Total Tasks and Service Requests: {self.opcount}")

         # Re-render table
        self.populate_table()

        self.footer_label.update("Lab Operations Board refreshed")
        self.srt_label.update("")


    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "refresh-btn":
            self.refresh_board()


    def on_mount(self):
        self.table.add_columns("Type", "ID", "Status", "Action", "Patient", "Parent")
        self.table.cursor_type = "row"
        self.table.show_cursor = True

        self.populate_table()
        self.table.focus()

            
    def on_data_table_row_selected(self, event: DataTable.RowSelected) -> None:
        fhir_id = event.row_key.value
        type = self.table.get_row(event.row_key)[0].strip()

        self.footer_label.update(f"Selected FHIR ID: {fhir_id}")

        if type == 'Task':
            taskauthoredOn = self.wflow.GetTaskAuthoredOn(fhir_id)
            if taskauthoredOn:
                self.srt_label.update(f"AuthoredOn: {taskauthoredOn}")
        else:
            if type == 'ServiceRequest':
                srvOccurence = self.wflow.GetSrvOccurence(fhir_id)
                if srvOccurence:
                    self.srt_label.update(f"Occurrence: {srvOccurence}")
# testing
if __name__ == "__main__":
    app = LabOpGridApp()
    app.run()