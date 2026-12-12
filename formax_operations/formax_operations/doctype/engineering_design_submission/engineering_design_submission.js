frappe.ui.form.on("Engineering Design Submission", {
  refresh(frm) {
    if (frm.is_new()) return;

    if (frm.doc.workflow_state === "Customer Changes Requested" && frm.doc.customer_comments) {
      frm.set_intro(
        __("The customer requested changes: {0}", [frappe.utils.escape_html(frm.doc.customer_comments)]),
        "orange"
      );
    }

    const canRevise =
      frm.doc.docstatus === 1 &&
      frm.doc.workflow_state === "Customer Changes Requested" &&
      frappe.user.has_role("Engineering User");

    if (canRevise) {
      frm.add_custom_button(__("Create New Revision"), () => {
        frappe.call({
          method: "formax_operations.revisions.create_revision",
          args: { source_name: frm.doc.name },
          freeze: true,
          callback(r) {
            if (r.message) {
              frappe.set_route("Form", "Engineering Design Submission", r.message);
            }
          },
        });
      });
    }
  },
});
