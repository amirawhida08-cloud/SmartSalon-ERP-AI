from datetime import datetime, timezone
from zoneinfo import ZoneInfo

from odoo import http
from odoo.http import request


class SalonWebsite(http.Controller):

    @http.route("/salon", type="http", auth="public", website=True)
    def salon(self, **kw):
        services = request.env["salon.service"].sudo().search([])
        return request.render("salon_management.salon_page",
                              {"services": services, "done": kw.get("done")})

    @http.route("/salon/book", type="http", auth="public", website=True, methods=["POST"])
    def book(self, **post):
        service = request.env["salon.service"].sudo().browse(int(post["service_id"])).exists()
        if not service:
            return request.redirect("/salon")
        # heure saisie en Tunisie, enregistrée en UTC
        local = datetime.fromisoformat(post["start"]).replace(tzinfo=ZoneInfo("Africa/Tunis"))
        request.env["salon.appointment"].sudo().create({
            "name": post["name"],
            "phone": post.get("phone"),
            "service_id": service.id,
            "start": local.astimezone(timezone.utc).replace(tzinfo=None),
        })
        return request.redirect("/salon?done=1")
