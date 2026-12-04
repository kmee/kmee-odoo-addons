# Copyright 2026 KMEE
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

{
    "name": "Import Declaration to Entry NF-e",
    "summary": "Entry NF-e of an import from the vendor bill and the import "
    "declaration (DI), typed or read from the Siscomex XML",
    "version": "18.0.1.0.0",
    "category": "Localisation",
    "license": "AGPL-3",
    "author": "KMEE",
    "maintainers": ["mileo"],
    "website": "https://github.com/KMEE/kmee-odoo-addons",
    "development_status": "Alpha",
    "depends": ["l10n_br_account_nfe"],
    "data": [
        "security/ir.model.access.csv",
        "wizards/import_declaration_wizard.xml",
    ],
    "installable": True,
}
