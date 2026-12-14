# Formax Operations

A custom Frappe app for **Formax Modular Pvt. Ltd.**, built on ERPNext v16 (developed on Frappe 16.52 and ERPNext 16.51).

## About the business

Formax Modular manufactures modular cabins and container-conversion buildings to order, from the customer's first enquiry to installation and after-sales service.
A customer's requirement becomes an estimate, a quotation and an order. Engineering then prepares drawings, and the customer approves them before anything is built.
Formax buys steel, panels, flooring and hardware, fabricates and assembles the cabin in house, and brings in contractors for electrical, AC, coating and interior work.
Finished cabins are inspected, delivered, installed on site and handed over, with warranty and service afterwards.
**The critical rule: manufacturing must not begin until the customer approves the engineering design.**

## What we do with ERPNext

Standard ERPNext carries most of the business:

- **CRM and selling:** Lead, Opportunity, Quotation, Sales Order
- **Projects:** one Project per order
- **Stock and manufacturing:** Items, multi-level BOMs (floor, wall and roof assemblies into the final cabin), Work Order, Job Card
- **Buying:** Material Request, RFQ, Supplier Quotation, Purchase Order, Purchase Receipt, Purchase Invoice, Payment Entry
- **Contractor work** is bought as service Items on Purchase Orders, not through the Subcontracting module, because contractors work at Formax's premises with their own materials
- **GST:** India Compliance

This app adds only what standard ERPNext cannot do: **customer design approval** and a **production gate**.

## Customizations

| Frappe / ERPNext concept | Where | What it does |
|---|---|---|
| Custom DocTypes (parent and child) | `formax/doctype/` | **Engineering Design Submission** (parent), **Engineering Design Drawing** and **Engineering Design Feedback File** (child tables) |
| Python controller | `engineering_design_submission.py` | `validate()` refuses duplicate drawing categories, and refuses to send a design to the customer unless every category has a file |
| Client script | `engineering_design_submission.js` | Shows the customer's comments in a banner when changes are requested, and a **Create New Revision** button for the Engineering User |
| Workflow | Engineering Design Approval | 8 states: Draft, Pending Internal Review, Changes Required, Approved for Customer, Pending Customer Approval, Customer Changes Requested, Customer Approved, Released for Manufacturing |
| Roles and permissions | `fixtures/` | Roles Engineering User and Engineering Manager, plus custom permission rows on the design, Project, Sales Order, Customer and Contact |
| Permission hooks | `permissions.py` | `has_permission` and `permission_query_conditions` restrict a customer to read-only access on his own designs |
| Whitelisted methods | `portal.py`, `revisions.py` | `submit_customer_decision` records the customer's decision with its checks. `create_revision` raises the next revision |
| Document events | `hooks.py` (`doc_events`) | Email on send to the customer, a real-time alert on the customer's response, and the production gate on Work Order submit |
| Email | `notifications.py` | `frappe.sendmail` sends the customer a link to the design |
| Real-time notifications | `notifications.py`, `public/js/formax.js` | `frappe.publish_realtime` shows an alert in the desk when the customer responds |
| Portal customization | `www/eds/`, `website_route_rules` | `/eds` lists a customer's designs, and `/eds/<name>` shows the drawings with Approve and Request Changes |
| Production gate | `production_gate.py` | A Work Order cannot be submitted unless its project has a design in Released for Manufacturing. No role can bypass it |
| Fixtures | `hooks.py` (`fixtures`) | Roles, workflow states, workflow actions, the workflow and the custom permission rows ship with the app |
| Database ORM | all modules | `frappe.get_all`, `get_doc`, `new_doc`, `db.get_value` and `db.exists` |

## Design approval flow

1. The **Engineering User** prepares the design with a file for every drawing category and sends it for internal review.
2. The **Engineering Manager** approves it, or asks for changes, then sends it to the customer.
3. The **customer** receives an email link, logs in to the portal and opens the drawings. He approves, or requests changes with a comment. He can never edit the design or reject it outright.
4. If changes were requested, the engineering team revises and resubmits. If approved, the design is customer approved.
5. The **Manufacturing Manager** releases it. Only then can a Work Order be submitted for that project.

## Installation

Requires ERPNext v16.

```bash
bench get-app <repository-url>
bench --site <site> install-app formax_operations
bench --site <site> migrate
bench build --app formax_operations
```

Fixtures ship with the app

## Layout

```
formax_operations/
├── formax/doctype/      custom DocTypes
├── fixtures/            roles, workflow, permissions
├── public/js/           desk script
├── www/eds/             customer portal pages
├── hooks.py
├── permissions.py       permission hooks
├── portal.py            customer decision method
├── revisions.py         create revision
├── notifications.py     email and real-time alert
└── production_gate.py   Work Order gate
```