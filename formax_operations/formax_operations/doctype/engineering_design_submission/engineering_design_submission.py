import frappe
from frappe import _
from frappe.model.document import Document

CHILD = "Engineering Design Drawing"
SEND_STATES = ("Approved for Customer", "Pending Customer Approval")

class EngineeringDesignSubmission(Document):
    def validate(self):
        self.validate_unique_categories()
        self.validate_all_categories_present()

    def required_categories(self):
        field = frappe.get_meta(CHILD).get_field("drawing_category")
        if field.fieldtype == "Link":
            return frappe.get_all(field.options, pluck="name")
        return [o.strip() for o in (field.options or "").split("\n") if o.strip()]

    def validate_unique_categories(self):
        seen = set()
        for row in self.drawings:
            if not row.drawing_category:
                continue
            if row.drawing_category in seen:
                frappe.throw(
                    _("Row {0}: the drawing category {1} is already listed.").format(
                        row.idx, frappe.bold(row.drawing_category)
                    )
                )
            seen.add(row.drawing_category)

    def validate_all_categories_present(self):
        if self.workflow_state not in SEND_STATES:
            return
        with_file = {row.drawing_category for row in self.drawings if row.drawing_file}
        missing = [c for c in self.required_categories() if c not in with_file]
        if missing:
            frappe.throw(
                _("A design can go to the customer only when every drawing category has a file. Missing: {0}").format(
                    ", ".join(missing)
                ),
                title=_("Drawings incomplete"),
            )

