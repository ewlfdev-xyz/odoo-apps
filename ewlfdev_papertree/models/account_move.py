from odoo import _, models

BILL_TYPES = ("in_invoice", "in_refund")


def _notify(title, message, kind="info"):
    """A client action that shows a toast in the web client."""
    return {
        "type": "ir.actions.client",
        "tag": "display_notification",
        "params": {
            "title": title,
            "message": message,
            "type": kind,
            "sticky": False,
        },
    }


class AccountMove(models.Model):
    _inherit = "account.move"

    def action_papertree_smart_upload(self):
        """Smart upload button on the Vendor Bills list.

        Placeholder. Later this opens the dialog that embeds the Papertree
        panel (ADR 2026-12-14-07). It is a list header button shown at all
        times, so it may be called on an empty recordset.
        """
        return _notify(
            _("Smart upload"),
            _("Coming soon: drop PDFs or photos here to get draft bills."),
        )

    def action_papertree_read_bill(self):
        """Read bill button on a draft vendor bill that arrived with a file.

        Placeholder. Later this opens the panel on the bill's attachment.
        """
        self.ensure_one()
        if self.move_type not in BILL_TYPES or self.state != "draft":
            return _notify(
                _("Read bill"),
                _("Only draft vendor bills can be read."),
                "warning",
            )
        has_file = self.env["ir.attachment"].search_count(
            [("res_model", "=", self._name), ("res_id", "=", self.id)], limit=1
        )
        if not has_file:
            return _notify(
                _("Read bill"),
                _("Attach the bill's PDF or photo first."),
                "warning",
            )
        return _notify(
            _("Read bill"),
            _("Coming soon: Papertree will read the attached file."),
        )
