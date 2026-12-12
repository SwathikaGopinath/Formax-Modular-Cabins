console.log("FORMAX JS LOADED");

$(document).ready(function () {
    console.log("FORMAX: Registering realtime listener");

    frappe.realtime.on("formax_eds_submitted", (data) => {
        console.log("FORMAX EVENT RECEIVED BY APP:", data);

        frappe.show_alert({
            message: `New Engineering Design Submission: ${data.title}`,
            indicator: "blue"
        });
    });
});