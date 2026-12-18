# Small Business ERP — Odoo 20 (Windows, no Docker)

A learning/demo custom Odoo addon for managing customers, products, and sales orders.

> Compatibility status: this module declares Odoo 20 compatibility and uses Odoo 17+ style `<list>` views, but it has **not** been executed against your local Odoo 20 installation in this package. Install it on a test database first and inspect the Odoo server log. Do not present it as production-ready until tested.

## 1. Requirements

- Odoo 20 Windows installer already installed.
- PostgreSQL 16 or newer (Odoo 20 requirement).
- A PostgreSQL login role for Odoo that can create databases. Do not configure Odoo to connect as the PostgreSQL superuser `postgres`.
- This project extracted to a stable folder, for example:
  `C:\Users\YOUR_USER\source\small-business-erp`

The module folder must be exactly:
`<project folder>\addons\small_business_erp`

## 2. Locate the Odoo Windows service and configuration

Open PowerShell as Administrator and run:

```powershell
Get-CimInstance Win32_Service |
  Where-Object { $_.Name -match 'odoo' -or $_.DisplayName -match 'odoo' } |
  Select-Object Name, State, StartName, PathName | Format-List
```

Look at `PathName` for the Odoo executable and any `-c` / `--config` argument. That tells you which config file the Windows service uses. If no config argument is shown, check the standard Odoo config locations or the folder beside `odoo-bin`:

```powershell
Get-ChildItem 'C:\Program Files' -Filter 'odoo.conf' -Recurse -ErrorAction SilentlyContinue |
  Select-Object -ExpandProperty FullName
```

Do not assume a path from an example; use the path found on your PC.

## 3. Check PostgreSQL

Check the installed version:

```powershell
psql --version
```

If `psql` is not recognized, open pgAdmin and check the server version in its dashboard, or run `psql.exe` from the PostgreSQL `bin` directory (usually `C:\Program Files\PostgreSQL\<version>\bin`). Odoo 20 requires PostgreSQL 16 or newer.

In pgAdmin, create a login role for Odoo if you do not already have one:

1. Connect to your PostgreSQL server as its administrator.
2. Open Login/Group Roles and create a role such as `odoo_dev`.
3. Set a password and enable **Can login** and **Create databases**.
4. Save the password securely. Do not use the PostgreSQL superuser `postgres` as Odoo's database user.

## 4. Add the custom addons folder to Odoo

Make a backup copy of the Odoo config file before editing it.

Open the config file identified in Step 2. Find the existing `addons_path` setting. Keep every existing standard/Enterprise addons path and append the full path to this project's `addons` directory, separated by a comma.

Example only (replace both paths and credentials with the values from your computer):

```ini
[options]
db_host = localhost
db_port = 5432
db_user = odoo_dev
db_password = YOUR_POSTGRES_PASSWORD
addons_path = C:/Program Files/Odoo 20.0/server/odoo/addons,C:/Users/YOUR_USER/source/small-business-erp/addons
```

Important:
- Do not replace the whole config with this example.
- Keep the existing `admin_passwd` (Odoo database-manager master password), `data_dir`, logging, and other working settings.
- `admin_passwd` is not the PostgreSQL password and is not the web login password.
- Use forward slashes in Windows paths to avoid escaping confusion.
- If `addons_path` already contains multiple directories, preserve them; do not duplicate the setting.

## 5. Restart Odoo

Find the exact service name from Step 2, then restart it in elevated PowerShell:

```powershell
Restart-Service -Name 'ACTUAL_ODOO_SERVICE_NAME'
Get-Service -Name 'ACTUAL_ODOO_SERVICE_NAME'
```

Replace the placeholder with the actual service name. Alternatively, use Windows Services (`services.msc`) to restart the Odoo service. If startup fails, inspect the Odoo log file path configured in `odoo.conf` and restore your backup config if necessary.

## 6. Create a test database and install the module

1. Open `http://localhost:8069`.
2. Create a new database named `small_business_db` (or use a separate test name).
3. Use the Odoo database-manager master password from `admin_passwd` when prompted.
4. Set the web administrator email/password of your choice.
5. Enable demo data if you want sample customer and products.
6. Log in, enable Developer Mode, open Apps, and select **Update Apps List**.
7. Search for **Small Business ERP** and click **Install**.

If the app is not listed:
- Verify the path points to the parent `addons` folder, not directly to `small_business_erp`.
- Verify `addons/small_business_erp/__manifest__.py` exists.
- Restart Odoo after editing the config.
- Check the Odoo server log for Python/XML errors.

## 7. Test the business workflow

With demo data enabled, you should see a sample customer and products. Otherwise create them manually.

1. Open **Small Business ERP → Inventory → Products**.
2. Create a product: Laptop, SKU `LAP-001`, sale price `45000`, cost price `39000`, quantity `10`.
3. Open **Small Business ERP → Sales → Customers** and create a customer, e.g. Abebe Trading.
4. Open **Small Business ERP → Sales → Sales Orders** and create an order for that customer.
5. Add a line for Laptop, quantity `2`. Selecting the product should fill its sale price.
6. Set tax rate to `15` to test tax calculation.
7. Save and check: untaxed amount `90,000` ETB, tax `13,500` ETB, total `103,500` ETB.
8. Click **Confirm**. The product quantity should change from `10` to `8`.
9. Click **Cancel** while the order is confirmed. Quantity should return to `10`.
10. Try confirming an order with insufficient stock and verify that Odoo rejects it.

Use a fresh test database for repeated tests so old orders do not affect stock.

## 8. Upgrade after changing Python/XML code

After changing module files:

1. Restart the Odoo service if Python code changed.
2. In Apps, open the module and click **Upgrade** (or update the Apps List first if needed).
3. Refresh the browser.
4. Check the server log if the upgrade fails.

Do not delete the database to apply code changes. Back up the database before important upgrades.

## 9. Run automated tests (advanced)

The included test is intended to check order totals, stock deduction, and cancellation. Running tests through the packaged Windows installer depends on the exact CLI executable and configuration path supplied by your installation. First identify the executable and config from the Windows service `PathName`; then use that same Odoo executable/config with the Odoo 20 test options for a separate disposable test database. Do not run tests against your only working database.

## 10. Project structure and what each file does

```text
small-business-erp/
├── addons/
│   └── small_business_erp/
│       ├── __init__.py
│       ├── __manifest__.py
│       ├── models/
│       │   ├── __init__.py
│       │   ├── customer.py
│       │   ├── product.py
│       │   └── sale_order.py
│       ├── views/
│       │   ├── customer_views.xml
│       │   ├── product_views.xml
│       │   ├── sale_order_views.xml
│       │   └── menu_views.xml
│       ├── security/ir.model.access.csv
│       ├── data/sequence.xml
│       ├── demo/demo_data.xml
│       └── tests/
│           ├── __init__.py
│           └── test_sales_order.py
├── docs/PROJECT_GUIDE.md
├── README.md
└── .gitignore
```

- `__manifest__.py`: module name, version, dependencies, and XML/CSV files to load.
- `__init__.py`: imports the Python models package.
- `models/customer.py`: customer model, fields, sales-order relationship, computed order count, and email validation.
- `models/product.py`: product model, SKU uniqueness, prices, quantity, and non-negative validation.
- `models/sale_order.py`: sales order and order-line models, sequence assignment, computed totals, validations, and order actions.
- `views/*.xml`: list/form screens, actions, buttons, and navigation menus.
- `security/ir.model.access.csv`: grants internal users CRUD permissions for the custom models.
- `data/sequence.xml`: creates automatic order references such as `SBO/2026/00001`.
- `demo/demo_data.xml`: optional sample customer and products.
- `tests/test_sales_order.py`: automated test for calculations and the simplified stock workflow.
- `docs/PROJECT_GUIDE.md`: learning guide, model relationships, and workflow explanation.

## 11. Important limitations before client/production use

This is a learning/demo module, not a complete production ERP:
- Stock is a simple custom numeric field. It does not use Odoo Inventory stock moves, reservations, warehouses, lots, or valuation.
- It does not create invoices, payments, accounting journal entries, or tax reports.
- Access rights are broad for internal users; production roles and record rules need design.
- Review concurrency, duplicate confirmation/cancellation, audit trail, currency rounding, and multi-company behavior before production.
- Install and test against the client's exact Odoo 20 edition/build and database before claiming compatibility.

## 12. Push to GitHub

From PowerShell, open the project root (the folder containing `README.md`):

```powershell
cd 'C:\Users\YOUR_USER\source\small-business-erp'
git init
git add .
git status
git commit -m "Initial Odoo 20 small business ERP module"
git branch -M main
git remote add origin https://github.com/YOUR_GITHUB_USERNAME/small-business-erp.git
git push -u origin main
```

Create an empty GitHub repository first. Replace the username and path placeholders. If the remote already exists, use `git remote set-url origin <repository-url>` instead of adding it again.

Do not commit passwords, database dumps, logs, or private client data.
