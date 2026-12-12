import frappe
from frappe import _


def execute(filters=None):
    filters = filters or {}

    columns = [
        {
            "label": _("EDS ID"),
            "fieldname": "name",
            "fieldtype": "Link",
            "options": "Engineering Design Submission",
            "width": 180,
        },
        {
            "label": _("Submission Title"),
            "fieldname": "submission_title",
            "fieldtype": "Data",
            "width": 200,
        },
        {
            "label": _("Project"),
            "fieldname": "project",
            "fieldtype": "Link",
            "options": "Project",
            "width": 180,
        },
        {
            "label": _("Customer"),
            "fieldname": "customer",
            "fieldtype": "Link",
            "options": "Customer",
            "width": 160,
        },
        {
            "label": _("Submission Type"),
            "fieldname": "submission_type",
            "fieldtype": "Data",
            "width": 160,
        },
        {
            "label": _("Revision"),
            "fieldname": "revision",
            "fieldtype": "Data",
            "width": 90,
        },
        {
            "label": _("Submission Date"),
            "fieldname": "submission_date",
            "fieldtype": "Date",
            "width": 120,
        },
        {
            "label": _("Workflow State"),
            "fieldname": "workflow_state",
            "fieldtype": "Data",
            "width": 180,
        },
    ]

    conditions = []

    if filters.get("project"):
        conditions.append("project = %(project)s")

    if filters.get("customer"):
        conditions.append("customer = %(customer)s")

    if filters.get("workflow_state"):
        conditions.append("workflow_state = %(workflow_state)s")

    where_clause = " AND ".join(conditions)

    if where_clause:
        where_clause = "WHERE " + where_clause

    data = frappe.db.sql(
        f"""
        SELECT
            name,
            submission_title,
            project,
            customer,
            submission_type,
            revision,
            submission_date,
            workflow_state
        FROM `tabEngineering Design Submission`
        {where_clause}
        ORDER BY modified DESC
        """,
        filters,
        as_dict=True,
    )

    return columns, data