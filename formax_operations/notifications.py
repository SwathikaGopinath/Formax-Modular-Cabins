import frappe
from frappe import _
from frappe.utils import escape_html, get_url

TARGET_STATE = "Pending Customer Approval"

def notify_customer_on_send(doc, method=None):
    # Fire only on the save that moves the design INTO the waiting state.
    if doc.workflow_state != TARGET_STATE or not doc.has_value_changed("workflow_state"):
        return

    user = frappe.db.get_value("Contact", doc.customer_contact, "user") if doc.customer_contact else None
    if not user or not frappe.db.get_value("User", user, "enabled"):
        frappe.msgprint(
            _("The customer contact has no portal login, so no email was sent."),
            indicator="orange",
            alert=True,
        )
        return

    link = get_url(f"/eds/{doc.name}")
    subject = _("Design {0} is ready for your review").format(doc.name)
    message = f"""
        <p>Dear {escape_html(doc.customer_contact)},</p>
        <p>The engineering design <b>{escape_html(doc.submission_title or doc.name)}</b>
        (revision {escape_html(doc.revision or "")}) for project {escape_html(doc.project or "")}
        is ready for your review.</p>
        <p><a href="{link}">Open the design</a> to view the drawings and approve them
        or request changes.</p>
        <p>Formax Modular Pvt. Ltd.</p>
    """

    frappe.sendmail(
        recipients=[user],
        subject=subject,
        message=message,
        reference_doctype=doc.doctype,
        reference_name=doc.name,
    )
def notify_engineering_manager(doc, method=None):
    if doc.workflow_state != "Pending Internal Review":
        return

    frappe.publish_realtime(
        event="formax_eds_submitted",
        message={
            "title": doc.submission_title or doc.name,
            "name": doc.name,
            "project": doc.project,
        },
        user="sujithms1018@gmail.com",
    )