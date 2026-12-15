from django.shortcuts import render


def contact(request):
    return render(request, "pages/contact.html")


def dealers(request):
    return render(request, "pages/dealers.html")


def about(request):
    return render(request, "pages/about.html")
