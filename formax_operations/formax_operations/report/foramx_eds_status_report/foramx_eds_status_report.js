frappe.query_reports["Formax EDS Status Report"] = {
    filters: [
        {
            fieldname: "project",
            label: __("Project"),
            fieldtype: "Link",
            options: "Project"
        },
        {
            fieldname: "customer",
            label: __("Customer"),
            fieldtype: "Link",
            options: "Customer"
        },
        {
            fieldname: "workflow_state",
            label: __("Workflow State"),
            fieldtype: "Link",
            options: "Workflow State"
        }
    ]
};