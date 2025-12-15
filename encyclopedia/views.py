import random
import markdown2

from django.shortcuts import render, redirect
from django.http import HttpResponseRedirect
from django.urls import reverse

from . import util


def index(request):
    return render(request, "encyclopedia/index.html", {
        "entries": util.list_entries()
    })


def entry(request, title):
    content = util.get_entry(title)
    if content is None:
        return render(request, "encyclopedia/error.html", {
            "message": "Page not found."
        })
    html_content = markdown2.markdown(content)
    return render(request, "encyclopedia/entry.html", {
        "title": title,
        "content": html_content
    })


def search(request):
    query = request.GET.get("q")
    entries = util.list_entries()

    # Case-insensitive exact match
    for entry in entries:
        if entry.lower() == query.lower():
            return HttpResponseRedirect(reverse("entry", args=[entry]))

    # Partial match results
    results = [entry for entry in entries if query.lower() in entry.lower()]
    return render(request, "encyclopedia/search.html", {
        "query": query,
        "results": results
    })


def new_page(request):
    if request.method == "POST":
        title = request.POST.get("title")
        content = request.POST.get("content")

        # Check if page already exists
        if util.get_entry(title):
            return render(request, "encyclopedia/new_page.html", {
                "error": "This page already exists!",
                "title": title,
                "content": content
            })

        # Save the new entry
        util.save_entry(title, content)
        return redirect("entry", title=title)

    # Handle GET request
    return render(request, "encyclopedia/new_page.html")


def random_page(request):
    entries = util.list_entries()
    if entries:
        entry = random.choice(entries)
        return redirect("entry", title=entry)
    else:
        return render(request, "encyclopedia/error.html", {
            "message": "No entries available."
        })
    
def edit_page(request, title):
    if request.method == "POST":
        content = request.POST.get("content")
        util.save_entry(title, content)
        return redirect("entry", title=title)
    else:
        content = util.get_entry(title)
        if content is None:
            return render(request, "encyclopedia/error.html", {
                "message": "Page not found."
            })
        return render(request, "encyclopedia/edit_page.html", {
            "title": title,
            "content": content
        })    