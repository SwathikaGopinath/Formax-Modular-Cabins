import frappe

DOCTYPE = "Engineering Design Submission"

CUSTOMER_VISIBLE_STATES = (
    "Pending Customer Approval",
    "Customer Changes Requested",
    "Customer Approved",
    "Released for Manufacturing",
)

def _is_portal_user(user):
    return frappe.db.get_value("User", user, "user_type") == "Website User"

def _contacts_of(user):
    return frappe.get_all("Contact", filters={"user": user}, pluck="name")

def has_permission(doc, ptype=None, user=None, **kwargs):
    user = user or frappe.session.user

    if not _is_portal_user(user):
        return True

    if ptype != "read":
        return False

    if doc.workflow_state not in CUSTOMER_VISIBLE_STATES:
        return False

    return doc.customer_contact in _contacts_of(user)

def get_permission_query_conditions(user=None):
    user = user or frappe.session.user

    if not _is_portal_user(user):
        return ""

    contacts = _contacts_of(user)
    if not contacts:
        return "1=0"

    contact_list = ", ".join(frappe.db.escape(c) for c in contacts)
    state_list = ", ".join(frappe.db.escape(s) for s in CUSTOMER_VISIBLE_STATES)
    return (
        f"`tab{DOCTYPE}`.customer_contact in ({contact_list}) "
        f"and `tab{DOCTYPE}`.workflow_state in ({state_list})"
    )
