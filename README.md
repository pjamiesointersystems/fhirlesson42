### Create Package Environment
uv init
### Create Virtual Environment
uv venv
### Activate environment
source .venv/bin/activate
### load packages through requirements.txt
uv add -r requirements.txt

### There are two challenges: Challenge1 - Medication Reconcilation, and Challenge2 - Lab Workflow, Managing a Basic Metabolic Panel Order

#### For Medication Reconcilation, you must first execute the batchsolution.json in order to create the initial MedicationRequest and MedicationStatement for Patient/7

#### Directions are provided to validate you have done this correctly using the medication.http file

#### Use the Juypter Notebook medicationinitial.ipynb to then craft and Medication Reconcilation solution, which if you get stuck can be found in notebook medication.ipynb


#### For challenge2 , follow the directions in workflow.http to set up the initial state. Here it is important to make sure you only have a single PlanDefition and Four ActivityDefinition that are used by the BMP workflow.

#### Most likely, you will not have any ActivityDefinitions or PlanDefinitions in your FHIR repository, you will then be able to easily add them by executing the FHIR Post requests in workflow.http.

#### Once the definitions are created and validated, use the Jupyter notebook to create the ServiceRequest for the BMP -- you can choose any patient you like.