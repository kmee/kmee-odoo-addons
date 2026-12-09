# Copyright 2026 KMEE
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from collections import defaultdict

from odoo import api, models
from odoo.exceptions import ValidationError


class ProductProduct(models.Model):
    _inherit = "product.product"

    @api.constrains("default_code", "active")
    def _check_default_code_guard(self):
        """Block an internal reference already used by another active product.

        Design (safe for programmatic creation, e.g. NF-e import, which looks a
        product up by the exact supplier code and creates it when not found):

        * only EXACT equality of the stored value blocks. Differences of case or
          surrounding blanks do not raise here (they only trigger a warning in
          the product form, see ``product.template``), so an import can never
          fail because a supplier wrote "ab-01" where the catalog has "AB-01";
        * only records whose ``default_code`` or ``active`` is being written are
          checked, so existing duplicates are neither rewritten (as OCA
          ``product_code_unique`` does on install) nor made uneditable;
        * archived products are ignored, and so are products of other companies
          (a product without company is shared and always counts). Only
          products visible to the current user (record rules / allowed
          companies) are considered, so a lookup made by the same user, such
          as the NF-e import one, and this check always agree;
        * ``allow_duplicate_default_code`` in the context bypasses the check.
        """
        if self.env.context.get("allow_duplicate_default_code"):
            return
        products = self.filtered(lambda p: p.default_code and p.active)
        if not products:
            return
        codes = list(set(products.mapped("default_code")))
        found = defaultdict(list)
        for other in self.env["product.product"].search(
            [("default_code", "in", codes), ("active", "=", True)]
        ):
            found[other.default_code].append(other)
        for product in products:
            company = product.company_id
            for other in found.get(product.default_code, []):
                if other.id == product.id:
                    continue
                if other.company_id and company and other.company_id != company:
                    continue
                raise ValidationError(
                    self.env._(
                        "There is already another active product with the "
                        "internal reference %(code)s. Use another reference "
                        "or leave it empty.",
                        code=product.default_code,
                    )
                )
