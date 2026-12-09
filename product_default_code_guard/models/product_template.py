# Copyright 2026 KMEE
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from odoo import api, models
from odoo.tools.sql import escape_psql


class ProductTemplate(models.Model):
    _inherit = "product.template"

    @api.onchange("default_code")
    def _onchange_default_code_duplicate_warning(self):
        """Warn (never block) when the reference differs from an existing one
        only by case or surrounding blanks."""
        code = (self.default_code or "").strip()
        if not code:
            return None
        pattern = escape_psql(code)
        same = (
            self.env["product.product"]
            .search(
                [
                    "|",
                    "|",
                    "|",
                    ("default_code", "=ilike", pattern),
                    ("default_code", "=ilike", f" {pattern}"),
                    ("default_code", "=ilike", f"{pattern} "),
                    ("default_code", "=ilike", f" {pattern} "),
                    ("product_tmpl_id", "!=", self._origin.id),
                    ("company_id", "in", [False, self.company_id.id]),
                ],
                limit=20,
            )
            .filtered(
                lambda p, code=code: (p.default_code or "").strip().casefold()
                == code.casefold()
            )
        )
        if not same:
            return None
        return {
            "warning": {
                "title": self.env._("Similar internal reference"),
                "message": self.env._(
                    "Another product already has the internal reference "
                    "%(code)s (ignoring case and blanks): %(names)s.",
                    code=same[0].default_code,
                    names=", ".join(same[:3].mapped("display_name")),
                ),
            }
        }

    @api.onchange("name")
    def _onchange_name_duplicate_warning(self):
        """Warn (never block) when another active product has the same name."""
        name = " ".join((self.name or "").split())
        if not name:
            return None
        origin_id = self._origin.id
        candidates = self.env["product.template"].search(
            [
                ("name", "=ilike", escape_psql(name)),
                ("id", "!=", origin_id),
                ("company_id", "in", [False, self.company_id.id]),
            ],
            limit=20,
        )
        same = candidates.filtered(
            lambda t, name=name: " ".join((t.name or "").split()).casefold()
            == name.casefold()
        )
        if not same:
            return None
        names = ", ".join(same[:3].mapped("display_name"))
        return {
            "warning": {
                "title": self.env._("Product with the same name"),
                "message": self.env._(
                    "There is already a product with this name: %(names)s. "
                    "Check whether you are not creating a duplicate.",
                    names=names,
                ),
            }
        }
