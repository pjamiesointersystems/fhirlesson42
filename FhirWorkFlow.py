from typing import List
from datetime import datetime
import uuid

from fhir.resources.servicerequest import ServiceRequest
from fhir.resources.plandefinition import PlanDefinition
from fhir.resources.activitydefinition import ActivityDefinition
from fhir.resources.task import Task
from fhir.resources.reference import Reference
from fhir.resources.codeableconcept import CodeableConcept


class FHIRWorkflow:
    """
    Minimal FHIR Workflow Engine

    - Matches ServiceRequest → PlanDefinition via LOINC code
    - Resolves ActivityDefinitions via definitionCanonical
    - Creates Task resources (not posted)
    """

    def __init__(
        self,
        service_requests: List[ServiceRequest],
        plan_definitions: List[PlanDefinition],
        activity_definitions: List[ActivityDefinition],
    ):
        self.service_requests = service_requests
        self.plan_definitions = plan_definitions
        self.activity_definitions = activity_definitions

        # Index ActivityDefinitions by canonical URL
        self.activity_index = {
            ad.url: ad for ad in activity_definitions if ad.url
        }

    # -----------------------------
    # Public API
    # -----------------------------

    def generate_tasks(self) -> List[Task]:
        """
        Entry point:
        For all ServiceRequests, generate required Tasks
        """
        tasks: List[Task] = []

        for sr in self.service_requests:
            plan = self._find_matching_plan(sr)
            if not plan:
                print(f"No PlanDefinition found for ServiceRequest/{sr.id}")
                continue

            tasks.extend(self._instantiate_tasks(sr, plan))

        return tasks

    # -----------------------------
    # Internal helpers
    # -----------------------------

    def _find_matching_plan(
        self,
        service_request: ServiceRequest
    ) -> PlanDefinition | None:
        """
        Match ServiceRequest → PlanDefinition using LOINC code
        """

        # Collect ServiceRequest LOINC codes
        sr_codes = {
            coding.code
            for coding in (service_request.code.coding or [])
            if coding.code
        }

        for plan in self.plan_definitions:
            if plan.status != "active":
                continue

            if not plan.topic:
                continue

            for topic in plan.topic:
                for coding in (topic.coding or []):
                    if coding.code in sr_codes:
                        return plan

        return None

    def _instantiate_tasks(
        self,
        service_request: ServiceRequest,
        plan_definition: PlanDefinition,
    ) -> List[Task]:
        """
        Create Task resources from PlanDefinition actions
        """
        tasks: List[Task] = []

        if not plan_definition.action:
            return tasks

        for action in plan_definition.action:
            canonical = action.definitionCanonical
            activity = self.activity_index.get(canonical)

            if not activity:
                print(f"Missing ActivityDefinition for {canonical}")
                continue

            task = self._create_task(
                service_request=service_request,
                activity_definition=activity,
                action=action,
            )

            tasks.append(task)

        return tasks


    def _create_task(
        self,
        service_request: ServiceRequest,
        activity_definition: ActivityDefinition,
        action,
        ) -> Task:
        """
        Build a Task resource (runtime instance)
        """

        return Task(
            id=str(uuid.uuid4()),
            status="requested",
            intent="order",
            code=CodeableConcept(
                text=(
                activity_definition.code.text
                if activity_definition.code
                else action.title
                )
            ),

            description=activity_definition.description,

            # Correct R4 field (not for_)
            focus=Reference(
                reference=service_request.subject.reference
            ),

            basedOn=[
                Reference(reference=f"ServiceRequest/{service_request.id}")
            ],

            #Pass canonical as a STRING (not list)
            instantiatesCanonical=activity_definition.url,

            authoredOn=datetime.utcnow().isoformat() + "Z",
        )

