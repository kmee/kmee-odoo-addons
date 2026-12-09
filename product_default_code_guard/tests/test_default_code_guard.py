# Copyright 2026 KMEE
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from odoo.exceptions import ValidationError
from odoo.tests import Form, TransactionCase, tagged


@tagged("post_install", "-at_install")
class TestDefaultCodeGuard(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.Product = cls.env["product.product"]
        cls.a = cls.Product.create({"name": "Item A", "default_code": "GRD_PI_0001"})

    def test_duplicate_blocked_on_create(self):
        with self.assertRaises(ValidationError):
            self.Product.create({"name": "Item B", "default_code": "GRD_PI_0001"})

    def test_case_or_blank_difference_is_not_blocked(self):
        """Programmatic creation (e.g. NF-e import, which looks the product up
        by the exact supplier code and creates it otherwise) must never fail."""
        self.Product.create({"name": "Item B", "default_code": "grd_pi_0001"})
        self.Product.create({"name": "Item C", "default_code": "GRD_PI_0001 "})

    def test_default_code_onchange_warns_on_case_difference(self):
        tmpl = self.env["product.template"].new({"default_code": "grd_pi_0001"})
        self.assertIn("warning", tmpl._onchange_default_code_duplicate_warning())
        tmpl = self.env["product.template"].new({"default_code": "OTHER-1"})
        self.assertIsNone(tmpl._onchange_default_code_duplicate_warning())

    def test_unarchive_into_duplicate_blocked(self):
        self.a.active = False
        b = self.Product.create({"name": "Item B", "default_code": "GRD_PI_0001"})
        with self.assertRaises(ValidationError):
            self.a.active = True
        b.unlink()
        self.a.active = True

    def test_other_company_is_ignored(self):
        company = self.env["res.company"].create({"name": "Other Co"})
        self.Product.create(
            {"name": "Item Z", "default_code": "GRD_Z_1", "company_id": company.id}
        )
        self.Product.create(
            {
                "name": "Item Y",
                "default_code": "GRD_Z_1",
                "company_id": self.env.company.id,
            }
        )
        # a shared product (no company) still conflicts with everyone
        with self.assertRaises(ValidationError):
            self.Product.create({"name": "Item W", "default_code": "GRD_PI_0001"})

    def test_validation_error_message_is_translated_to_pt_BR(self):
        self.env["res.lang"]._activate_lang("pt_BR")
        self.env["ir.module.module"]._load_module_terms(
            ["product_default_code_guard"], ["pt_BR"]
        )
        with self.assertRaises(ValidationError) as cm:
            self.Product.with_context(lang="pt_BR").create(
                {"name": "Item B", "default_code": "GRD_PI_0001"}
            )
        message = str(cm.exception)
        self.assertIn("Já existe outro produto ativo com a referência interna", message)
        self.assertIn("GRD_PI_0001", message)
        self.assertNotIn("There is already another active", message)
        warning = (
            self.env["product.template"]
            .with_context(lang="pt_BR")
            .new({"name": "Item A"})
            ._onchange_name_duplicate_warning()["warning"]
        )
        self.assertEqual(warning["title"], "Produto com o mesmo nome")

    def test_message_does_not_leak_product_name(self):
        with self.assertRaises(ValidationError) as cm:
            self.Product.create({"name": "Item B", "default_code": "GRD_PI_0001"})
        self.assertNotIn("Item A", str(cm.exception))

    def test_underscore_is_not_a_wildcard(self):
        self.Product.create({"name": "Item B", "default_code": "GRDXPIX0001"})

    def test_duplicate_blocked_on_write(self):
        b = self.Product.create({"name": "Item B", "default_code": "GRD_PI_0002"})
        with self.assertRaises(ValidationError):
            b.default_code = "GRD_PI_0001"

    def test_duplicate_blocked_from_template_form(self):
        with self.assertRaises(ValidationError):
            self.env["product.template"].create(
                {"name": "Item C", "default_code": "GRD_PI_0001"}
            )

    def test_empty_code_never_blocked(self):
        self.Product.create({"name": "No code 1"})
        self.Product.create({"name": "No code 2", "default_code": False})

    def test_archived_product_is_ignored(self):
        self.a.active = False
        self.Product.create({"name": "Item B", "default_code": "GRD_PI_0001"})

    def test_existing_duplicates_stay_editable(self):
        # a legacy duplicate (created bypassing the guard) can still be edited
        # in fields other than the code, and fixed by changing the code
        legacy = self.Product.with_context(allow_duplicate_default_code=True).create(
            {"name": "Legacy", "default_code": "GRD_PI_0001"}
        )
        legacy.write({"name": "Legacy renamed", "list_price": 12})
        legacy.default_code = "GRD_PI_0003"
        self.assertEqual(legacy.default_code, "GRD_PI_0003")

    def test_copy_does_not_break(self):
        copy = self.a.product_tmpl_id.copy()
        self.assertNotEqual(copy.default_code, "GRD_PI_0001")

    def test_name_onchange_warns_but_saves(self):
        with Form(self.env["product.template"]) as form:
            form.name = "Item A"
        self.assertTrue(form.record.id)
        res = self.env["product.template"].new({"name": "Item A"})
        warning = res._onchange_name_duplicate_warning()
        self.assertIn("warning", warning)
        res = self.env["product.template"].new({"name": "Unique name 123"})
        self.assertIsNone(res._onchange_name_duplicate_warning())

    def test_vendor_code_warning(self):
        vendor = self.env["res.partner"].create({"name": "Vendor"})
        other = self.Product.create({"name": "Item V"})
        self.env["product.supplierinfo"].create(
            {
                "partner_id": vendor.id,
                "product_code": "V-1",
                "product_tmpl_id": self.a.product_tmpl_id.id,
                "price": 1,
            }
        )
        line = self.env["product.supplierinfo"].new(
            {
                "partner_id": vendor.id,
                "product_code": "v-1",
                "product_tmpl_id": other.product_tmpl_id.id,
            }
        )
        self.assertIn("warning", line._onchange_product_code_duplicate_warning())
        same = self.env["product.supplierinfo"].new(
            {
                "partner_id": vendor.id,
                "product_code": "V-1",
                "product_tmpl_id": self.a.product_tmpl_id.id,
            }
        )
        self.assertIsNone(same._onchange_product_code_duplicate_warning())

    def test_same_batch_duplicates_blocked(self):
        with self.assertRaises(ValidationError):
            self.Product.create(
                [
                    {"name": "Batch 1", "default_code": "GRD_BATCH_1"},
                    {"name": "Batch 2", "default_code": "GRD_BATCH_1"},
                ]
            )

    def test_write_on_multiple_records_blocked(self):
        b = self.Product.create({"name": "Item B", "default_code": "GRD_PI_0002"})
        c = self.Product.create({"name": "Item C", "default_code": "GRD_PI_0003"})
        with self.assertRaises(ValidationError):
            (b | c).write({"default_code": "GRD_PI_0001"})
        # the same new code on two records at once is also a duplicate
        with self.assertRaises(ValidationError):
            (b | c).write({"default_code": "GRD_PI_0009"})

    def test_company_vs_no_company(self):
        company = self.env["res.company"].create({"name": "Co Guard"})
        self.Product.create(
            {"name": "Item Q", "default_code": "GRD_Q_1", "company_id": company.id}
        )
        # a shared product (no company) conflicts with a company product
        # visible to the user (superuser sees every company)
        with self.assertRaises(ValidationError):
            self.Product.create({"name": "Item R", "default_code": "GRD_Q_1"})
        # and a company product conflicts with a shared one
        self.Product.create({"name": "Item S", "default_code": "GRD_S_1"})
        with self.assertRaises(ValidationError):
            self.Product.create(
                {
                    "name": "Item T",
                    "default_code": "GRD_S_1",
                    "company_id": company.id,
                }
            )

    def test_invisible_other_company_does_not_block_shared_product(self):
        """NF-e import looks the product up as the user (record rules) and
        creates a shared one when not found: it must not clash with a product
        of a company the user cannot see."""
        other = self.env["res.company"].create({"name": "Hidden Co"})
        self.Product.create(
            {"name": "Item H", "default_code": "GRD_H_1", "company_id": other.id}
        )
        user = self.env["res.users"].create(
            {
                "name": "Guard Buyer",
                "login": "guard_buyer",
                "company_id": self.env.company.id,
                "company_ids": [(6, 0, self.env.company.ids)],
                "groups_id": [
                    (
                        6,
                        0,
                        [
                            self.env.ref("base.group_user").id,
                            self.env.ref("product.group_product_manager").id,
                        ],
                    )
                ],
            }
        )
        env_user = self.env(user=user)
        env_user["product.product"].create(
            {"name": "Item H shared", "default_code": "GRD_H_1"}
        )
        # same company still blocks for that user
        env_user["product.product"].create(
            {
                "name": "Item M",
                "default_code": "GRD_M_1",
                "company_id": self.env.company.id,
            }
        )
        with self.assertRaises(ValidationError):
            env_user["product.product"].create(
                {
                    "name": "Item M2",
                    "default_code": "GRD_M_1",
                    "company_id": self.env.company.id,
                }
            )
