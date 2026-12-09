# Copyright 2026 KMEE
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from odoo import api, models
from odoo.tools.sql import escape_psql


class ProductSupplierinfo(models.Model):
    _inherit = "product.supplierinfo"

    @api.onchange("partner_id", "product_code")
    def _onchange_product_code_duplicate_warning(self):
        """Warn (never block) when the vendor code already points to another
        product for the same vendor."""
        code = (self.product_code or "").strip()
        if not code or not self.partner_id:
            return None
        tmpl = self.product_tmpl_id or self.env["product.template"].browse(
            self.env.context.get("default_product_tmpl_id")
        )
        domain = [
            ("partner_id", "=", self.partner_id.id),
            ("product_code", "=ilike", escape_psql(code)),
        ]
        if self._origin.id:
            domain.append(("id", "!=", self._origin.id))
        others = self.env["product.supplierinfo"].search(domain, limit=20)
        others = others.filtered(
            lambda s, code=code: (s.product_code or "").strip().casefold()
            == code.casefold()
            and s.product_tmpl_id != tmpl._origin
        )
        if not others:
            return None
        return {
            "warning": {
                "title": self.env._("Vendor code already in use"),
                "message": self.env._(
                    "The code %(code)s of this vendor is already used for: "
                    "%(names)s.",
                    code=code,
                    names=", ".join(others[:3].mapped("product_tmpl_id.display_name")),
                ),
            }
        }
