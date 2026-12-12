import re

import frappe
from frappe import _
from frappe.utils import cstr, nowdate

DOCTYPE = "Engineering Design Submission"
SOURCE_STATE = "Customer Changes Requested"

COPY_FIELDS = [
    "naming_series",
    "project",
    "customer",
    "sales_order",
    "customer_contact",
    "submission_title",
]
DRAWING_FIELDS = [
    "drawing_category",
    "drawing_number",
    "drawing_revision",
    "drawing_file",
    "description",
]

def _next_revision(current):
    """R0 -> R1, 1 -> 2, V3 -> V4: add one to the trailing number."""
    current = cstr(current)
    match = re.search(r"(\d+)\s*$", current)
    if not match:
        frappe.throw(
            _("Cannot work out the next revision from '{0}'. Please tell your administrator.").format(current)
        )
    return current[: match.start(1)] + str(int(match.group(1)) + 1)

@frappe.whitelist(methods=["POST"])
def create_revision(source_name):
    frappe.only_for("Engineering User")

    old = frappe.get_doc(DOCTYPE, source_name, for_update=True)
    old.check_permission("read")

    if old.workflow_state != SOURCE_STATE:
        frappe.throw(_("A revision can only be created after the customer requested changes"))

    existing = frappe.db.exists(DOCTYPE, {"previous_submission": old.name, "docstatus": ["!=", 2]})
    if existing:
        frappe.throw(_("A revision already exists: {0}").format(existing))

    new = frappe.new_doc(DOCTYPE)
    for fieldname in COPY_FIELDS:
        new.set(fieldname, old.get(fieldname))
    new.submission_type = "Revised Design"
    new.revision = _next_revision(old.revision)
    new.submission_date = nowdate()
    new.previous_submission = old.name
    new.prepared_by = frappe.session.user
    for row in old.drawings:
        new.append("drawings", {field: row.get(field) for field in DRAWING_FIELDS})

    new.insert()
    return new.name
 