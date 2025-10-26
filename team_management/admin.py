# Register your models here.
from django.contrib import admin
from .models import Team

@admin.register(Team)
class TeamAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "user", "league", "created_at")
    search_fields = ("name", "user__email")
    ordering = ("-id",)