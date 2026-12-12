import frappe
from frappe import _

no_cache = 1

def get_context(context):
    if frappe.session.user == "Guest":
        frappe.local.flags.redirect_location = "/login?redirect-to=/eds"
        raise frappe.Redirect

    context.designs = frappe.get_list(
        "Engineering Design Submission",
        fields=[
            "name",
            "submission_title",
            "submission_type",
            "revision",
            "submission_date",
            "project",
            "workflow_state",
        ],
        order_by="modified desc",
    )
    context.title = _("My Engineering Designs")
