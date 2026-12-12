import frappe
from frappe import _
from frappe.model.workflow import get_workflow
from frappe.utils import cstr, now_datetime, nowdate

DOCTYPE = "Engineering Design Submission"
WAITING_STATE = "Pending Customer Approval"
MAX_COMMENT_LENGTH = 2000

# decision sent by the page -> (workflow action, value stored in customer_decision)
DECISIONS = {
    "approve": ("Approve", "Approved"),
    "request_changes": ("Request Changes", "Changes Requested"),
}

@frappe.whitelist(methods=["POST"])
def submit_customer_decision(eds_name, decision, comments=None):
    user = frappe.session.user
    if user == "Guest" or frappe.db.get_value("User", user, "user_type") != "Website User":
        frappe.throw(_("Not permitted"), frappe.PermissionError)

    if decision not in DECISIONS:
        frappe.throw(_("Invalid decision"))
    action, decision_value = DECISIONS[decision]

    comments = cstr(comments).strip()
    if len(comments) > MAX_COMMENT_LENGTH:
        frappe.throw(_("Comments are too long"))
    if decision == "request_changes" and not comments:
        frappe.throw(_("Please describe the changes you need"))

    # Same answer for "missing" and "not yours", and the row is locked while we check.
    try:
        doc = frappe.get_doc(DOCTYPE, eds_name, for_update=True)
        doc.check_permission("read")  # runs the step 1 hook: is this his design?
    except (frappe.DoesNotExistError, frappe.PermissionError):
        raise frappe.PermissionError(_("You are not permitted to respond to this design"))

    if doc.workflow_state != WAITING_STATE or doc.docstatus != 0:
        frappe.throw(_("This design is no longer waiting for your response"))

    workflow = get_workflow(DOCTYPE)
    transition = next(
        (t for t in workflow.transitions if t.state == doc.workflow_state and t.action == action),
        None,
    )
    if not transition:
        frappe.throw(_("The approval workflow is not configured correctly"))
    next_state = next(s for s in workflow.states if s.state == transition.next_state)

    fieldtype = frappe.get_meta(DOCTYPE).get_field("customer_response_date").fieldtype
    doc.customer_decision = decision_value
    doc.customer_comments = comments
    doc.customer_response_date = now_datetime() if fieldtype == "Datetime" else nowdate()
    doc.workflow_state = transition.next_state

    # Only now, after our own checks, skip the DocType permission gate.
    # validate_workflow still checks that this transition is allowed for his role.
    doc.flags.ignore_permissions = True
    if str(next_state.doc_status) == "1":
        doc.submit()
    else:
        doc.save()
    doc.add_comment("Workflow", _(transition.next_state))

    return {"workflow_state": doc.workflow_state}
