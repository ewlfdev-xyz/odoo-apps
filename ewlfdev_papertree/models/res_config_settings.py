from odoo import fields, models

DEFAULT_SERVICE_URL = "https://papertree.ewlfdev.xyz"


class ResConfigSettings(models.TransientModel):
    _inherit = "res.config.settings"

    # The database key isn't a settings field: the Activate button in the
    # settings block (static/src/activation) stores it as the
    # papertree.database_key system parameter from the browser.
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
