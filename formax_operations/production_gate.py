import frappe
from frappe import _

EDS = "Engineering Design Submission"
RELEASED_STATE = "Released for Manufacturing"

def _project_of(work_order):
    if work_order.get("project"):
        return work_order.get("project")
    if work_order.get("sales_order"):
        return frappe.db.get_value("Sales Order", work_order.get("sales_order"), "project")
    return None

def check_design_released(doc, method=None):
    project = _project_of(doc)
    if not project:
        frappe.throw(
            _("Link this Work Order to a project. Production can only start for a project that has a released engineering design."),
            title=_("Production Gate"),
        )

    designs = frappe.get_all(
        EDS,
        filters={"project": project, "docstatus": ["!=", 2]},
        fields=["name", "workflow_state", "docstatus"],
    )

    if not designs:
        frappe.throw(
            _("Project {0} has no Engineering Design Submission.").format(frappe.bold(project)),
            title=_("Production Gate"),
        )

    released = [d for d in designs if d.docstatus == 1 and d.workflow_state == RELEASED_STATE]
    if not released:
        found = ", ".join(f"{d.name} ({d.workflow_state})" for d in designs)
        frappe.throw(
            _("Project {0} has no design in the state '{1}'. Designs found: {2}.").format(
                frappe.bold(project), RELEASED_STATE, found
            ),
            title=_("Production Gate"),
        )
