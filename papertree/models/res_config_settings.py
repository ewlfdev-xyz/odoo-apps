from odoo import fields, models

DEFAULT_SERVICE_URL = "https://papertree.ewlfdev.xyz"


class ResConfigSettings(models.TransientModel):
    _inherit = "res.config.settings"

    # Placeholders. Per the design, the key is issued when the database
    # registers with our service on install; for now it can be typed in.
    papertree_api_key = fields.Char(
        string="Papertree API key",
        config_parameter="papertree.api_key",
    )
    papertree_service_url = fields.Char(
        string="Papertree service URL",
        config_parameter="papertree.service_url",
        default=DEFAULT_SERVICE_URL,
    )
    papertree_help_improve = fields.Boolean(
        string="Help improve Papertree",
        config_parameter="papertree.help_improve",
    )

    def action_papertree_buy_credits(self):
        """Buy credits button. Placeholder for the hosted checkout (ADR 04)."""
        url = (
            self.env["ir.config_parameter"].sudo().get_str("papertree.service_url")
            or DEFAULT_SERVICE_URL
        )
        return {
            "type": "ir.actions.act_url",
            "url": url.rstrip("/") + "/coming-soon.html",
            "target": "new",
        }
