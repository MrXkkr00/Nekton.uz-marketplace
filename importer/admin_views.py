import re
import shutil
import uuid
from pathlib import Path

from django import forms
from django.conf import settings
from django.contrib import admin, messages
from django.contrib.admin.views.decorators import staff_member_required
from django.http import HttpResponse, HttpResponseBadRequest
from django.shortcuts import redirect, render

from catalog.exports import products_xlsx
from .excel import run_import

TOKEN_RE = re.compile(r"^[0-9a-f]{32}$")


class ImportForm(forms.Form):
    uz_file = forms.FileField(label="Tavarlar.xlsx (o'zbekcha)")
    ru_file = forms.FileField(label="Tavarlar_rus.xlsx (ruscha)")


def _import_dir(token: str) -> Path:
    return Path(settings.MEDIA_ROOT) / "imports" / token


def _render(request, **ctx):
    return render(request, "importer/import.html", {
        **admin.site.each_context(request), "title": "Excel'dan import", **ctx,
    })


@staff_member_required
def import_view(request):
    if request.method == "POST" and request.POST.get("confirm"):
        token = request.POST.get("token", "")
        folder = _import_dir(token)
        if not TOKEN_RE.match(token) or not folder.exists():
            return HttpResponseBadRequest("Import fayllari topilmadi, qaytadan yuklang.")
        report = run_import(folder / "uz.xlsx", folder / "ru.xlsx", dry_run=False)
        shutil.rmtree(folder, ignore_errors=True)
        if report.ok:
            messages.success(request, (
                f"Import tugadi: {report.products_created} ta yangi, {report.products_updated} ta yangilangan mahsulot."
            ))
            return redirect("admin:catalog_product_changelist")
        return _render(request, form=ImportForm(), report=report)

    if request.method == "POST":
        form = ImportForm(request.POST, request.FILES)
        if form.is_valid():
            token = uuid.uuid4().hex
            folder = _import_dir(token)
            folder.mkdir(parents=True)
            for field, name in (("uz_file", "uz.xlsx"), ("ru_file", "ru.xlsx")):
                with open(folder / name, "wb") as fh:
                    for chunk in form.cleaned_data[field].chunks():
                        fh.write(chunk)
            report = run_import(folder / "uz.xlsx", folder / "ru.xlsx", dry_run=True)
            return _render(request, form=ImportForm(), report=report, token=token)
    else:
        form = ImportForm()
    return _render(request, form=form)


@staff_member_required
def export_view(request, lang: str):
    if lang not in ("uz", "ru"):
        return HttpResponseBadRequest()
    name = "Tavarlar.xlsx" if lang == "uz" else "Tavarlar_rus.xlsx"
    resp = HttpResponse(
        products_xlsx(lang),
        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )
    resp["Content-Disposition"] = f'attachment; filename="{name}"'
    return resp
