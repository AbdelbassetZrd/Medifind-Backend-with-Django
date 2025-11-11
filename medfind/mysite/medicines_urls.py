from django.urls import path 
from . import views


urlpatterns = [
     path("", views.MedicinesListCreate.as_view(), name="Medecines-view"),
     path("search/", views.SearchBrandInFamilyView.as_view(), name="Search-brand-in-family-view"),
]