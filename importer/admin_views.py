from django.contrib.admin.views.decorators import staff_member_required
from django.http import HttpResponse, HttpResponseBadRequest

from catalog.exports import products_xlsx


@staff_member_required
def export_view(request, lang: str):
    """Download the catalog in the bot's Excel layout (report only; there is no upload)."""
    names = {"uz": "Tavarlar.xlsx", "ru": "Tavarlar_rus.xlsx", "en": "Tavarlar_eng.xlsx"}
    if lang not in names:
        return HttpResponseBadRequest()
    name = names[lang]
    resp = HttpResponse(
        products_xlsx(lang),
        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )
    resp["Content-Disposition"] = f'attachment; filename="{name}"'
    return resp
