import requests
import base64
import json
from typing import List, Dict
from datetime import datetime
# fhirpathpy library
from fhir.resources.servicerequest import ServiceRequest 
from fhir.resources.plandefinition import PlanDefinition
from fhir.resources.activitydefinition import ActivityDefinition
from fhir.resources.task import Task
from fhirpathpy import evaluate
from FhirWorkFlow import FHIRWorkflow

# Configuration
BASE_URL = "http://localhost:8080/csp/healthshare/demo/fhir/r4"
USERNAME = "_System"
PASSWORD = "ISCDEMO"
HEADERS = {
    "Authorization": "Basic " + base64.b64encode(f"{USERNAME}:{PASSWORD}".encode()).decode(),
    "Accept": "*/*",
    "Content-Type": "application/fhir+json",
    "Accept-Encoding": "gzip, deflate, br",
    "Prefer": "return=representation"
}


class WorflowOrchestrator:

    def GetServiceRequests(self) -> List[ServiceRequest]:
        result = []
        response = requests.get(
        f'{BASE_URL}/ServiceRequest',  #  base FHIR endpoint
        headers=HEADERS      
        )

        bundle = response.json()
        # Use FHIRPath to gather all ServiceRequest objects
        # The path "Bundle.entry.resource.id" will collect each resource within the entries
        entries = evaluate(bundle, "entry.resource")
        # collect only ServiceRequest
    
        svr = [ServiceRequest.parse_obj(sr) for sr in entries if sr.get("resourceType") == "ServiceRequest"]
        return svr
    
    def GetPlanDefinitions(self) -> List[PlanDefinition]:
        result = []
        response = requests.get(
        f'{BASE_URL}/PlanDefinition',  #  base FHIR endpoint
        headers=HEADERS      
        )
        bundle = response.json()
        # Use FHIRPath to gather all ServiceRequest objects
        # The path "Bundle.entry.resource.id" will collect each resource within the entries
        entries = evaluate(bundle, "entry.resource")
        # collect only ServiceRequest
    
        pd = [PlanDefinition.parse_obj(pd) for pd in entries if pd.get("resourceType") == "PlanDefinition"]
        return pd
    
    def GetActivityDefinitions(self) -> List[ActivityDefinition]:
        result = []
        response = requests.get(
        f'{BASE_URL}/ActivityDefinition',  #  base FHIR endpoint
        headers=HEADERS      
        )
        bundle = response.json()
        # Use FHIRPath to gather all ServiceRequest objects
        # The path "Bundle.entry.resource.id" will collect each resource within the entries
        entries = evaluate(bundle, "entry.resource")
        # collect only ServiceRequest
    
        ad = [ActivityDefinition.parse_obj(ad) for ad in entries if ad.get("resourceType") == "ActivityDefinition"]
        return ad
    
    def GetTasks(self) -> List[Task]:
        result = []
        response = requests.get(
        f'{BASE_URL}/Task',  #  base FHIR endpoint
        headers=HEADERS      
        )
        bundle = response.json()
        # Use FHIRPath to gather all ServiceRequest objects
        # The path "Bundle.entry.resource" will collect each resource within the entries
        entries = evaluate(bundle, "entry.resource")
        # collect only Task
    
        tasks = [Task.parse_obj(tk) for tk in entries if tk.get("resourceType") == "Task"]
        return tasks
    
    def GetTaskAuthoredOn(self,taskId) -> str:
        response = requests.get(
        f'{BASE_URL}/Task/{taskId}',  #  base FHIR endpoint
        headers=HEADERS      
        )
        task = response.json()
        if task == None:
           return ""
        else:
           return task["authoredOn"]
    
    def GetSrvOccurence(self,srvId) -> str:
        response = requests.get(
        f'{BASE_URL}/ServiceRequest/{srvId}',  #  base FHIR endpoint
        headers=HEADERS      
        )
        srv = response.json()
        if srv == None:
           return ""
        srv = response.json()
        return srv["occurrenceDateTime"]

    
    def PostTasks(self, tasks: List[Task]) -> None:
        for task in tasks:
            response = requests.post(
            f'{BASE_URL}/Task',  #  base FHIR endpoint
             headers=HEADERS,
             data=task.json()   
            )
            print(f'Task: {task.code.text} posted with status code: {response.status_code}')

    def Orchestrate (self) -> List[Task]:
        svr = workflow.GetServiceRequests()
        pd = workflow.GetPlanDefinitions()
        ad = workflow.GetActivityDefinitions()
        fhirwork = FHIRWorkflow(svr, pd, ad)
        tasks = fhirwork.generate_tasks()
        workflow.PostTasks(tasks)
        return tasks
    
    

if __name__ == "__main__":
    workflow = WorflowOrchestrator()
    workflow.Orchestrate()
    # tasks = workflow.Orchestrate()
    # for task in tasks:
    #   print(task.code.text, " → ", task.status)
   
   