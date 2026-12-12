import frappe
from urllib.parse import quote
from frappe.utils import cstr
from frappe import _

no_cache = 1

def get_context(context):
    name = frappe.form_dict.get("name")

    if frappe.session.user == "Guest":
        frappe.local.flags.redirect_location = "/login?redirect-to=" + quote("/eds/" + cstr(name), safe="/")
        raise frappe.Redirect

    # A missing record and a forbidden record give the same answer,
    # so a customer can't probe which design numbers exist.
    try:
        doc = frappe.get_doc("Engineering Design Submission", name)
        doc.check_permission("read")  # runs your has_permission hook
    except (frappe.DoesNotExistError, frappe.PermissionError):
        raise frappe.PermissionError(_("You are not permitted to view this design"))

    # Pass only the fields the customer may see, never the whole document.
    context.eds = frappe._dict(
        name=doc.name,
        submission_title=doc.submission_title,
        submission_type=doc.submission_type,
        revision=doc.revision,
        submission_date=doc.submission_date,
        project=doc.project,
        customer=doc.customer,
        workflow_state=doc.workflow_state,
        customer_decision=doc.customer_decision,
        customer_comments=doc.customer_comments,
        customer_response_date=doc.customer_response_date,
    )
    context.drawings = [
        frappe._dict(
            category=d.drawing_category,
            revision=d.drawing_revision,
            file=d.drawing_file,
            description=d.description,
        )
        for d in doc.drawings
    ]
    context.can_respond = doc.workflow_state == "Pending Customer Approval" and doc.docstatus == 0
    context.title = doc.name
